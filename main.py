import uvicorn
from fastapi import FastAPI, Request, Depends, BackgroundTasks
from contextlib import asynccontextmanager
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session, joinedload
from typing import List
from datetime import datetime

from src.db.database import init_db, SessionLocal, Race, Runner
from src.data.horses.ingestor import HorseRacingIngestor
from src.data.greyhounds.ingestor import GreyhoundIngestor

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    yield
    # Shutdown (if needed)
    pass


app = FastAPI(title="UK Racing Predictor", lifespan=lifespan)

# Mount static files
app.mount("/static", StaticFiles(directory="src/web/static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="src/web/templates")

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.middleware("http")
async def add_no_cache_header(request: Request, call_next):
    response = await call_next(request)
    if "static" in request.url.path:
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

@app.get("/api/races")
def get_races(db: Session = Depends(get_db)):
    # Fetch races join with runners
    # For now just return top 50 races
    races = db.query(Race).options(joinedload(Race.runners)).limit(50).all()
    return races

@app.post("/api/ingest")
def trigger_ingest(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    background_tasks.add_task(run_ingestion, db)
    return {"message": "Ingestion started in background"}

def run_ingestion(db: Session):
    print("Starting ingestion...")
    
    # --- 1. Ingest Greyhounds ---
    try:
        print("Fetching Greyhound data...")
        dog_ingestor = GreyhoundIngestor()
        dogs = dog_ingestor.get_daily_runners()
        
        # Group by Race ID
        races_data = {}
        for dog in dogs:
            rid = dog['race_id']
            if rid not in races_data:
                races_data[rid] = {'info': dog, 'runners': []}
            races_data[rid]['runners'].append(dog)
            
        for race_id, data in races_data.items():
            sample = data['info']
            runners = data['runners']
            
            # Create/Update Race
            race = db.query(Race).filter(Race.id == race_id).first()
            
            # Parse time
            try:
                if len(sample['time']) == 5: 
                    today = datetime.now().date()
                    h, m = map(int, sample['time'].split(':'))
                    off_time = datetime(today.year, today.month, today.day, h, m)
                else:
                    off_time = datetime.fromisoformat(sample['time'].replace('Z', '+00:00'))
            except:
                off_time = datetime.now()

            if not race:
                race = Race(
                    id=race_id,
                    sport='Greyhound',
                    course=sample['course'],
                    off_time=off_time,
                    race_name=f"{sample['time']} {sample['course']}",
                    grade=sample.get('grade')
                )
                db.add(race)
            else:
                # Update stats if needed, or just clear runners
                db.query(Runner).filter(Runner.race_id == race_id).delete()
            
            db.commit() # Commit race changes/deletion
            
            # Add Runners
            for dog in runners:
                runner = Runner(
                    race_id=race_id,
                    name=dog['dog_name'],
                    trap=int(dog['trap']) if dog['trap'] else None,
                    trainer=dog['trainer'],
                    form_string=dog['form'],
                    win_probability=dog.get('win_probability'),
                    insight_text=dog.get('insight_text')
                )
                db.add(runner)
            db.commit()
            
        print(f"Ingested {len(dogs)} greyhounds across {len(races_data)} races.")
            
    except Exception as e:
        print(f"Error ingesting greyhounds: {e}")
        db.rollback()

    # --- 2. Ingest Horses ---
    try:
        print("Fetching Horse data from Sporting Life...")
        from src.data.sporting_life.ingestor import SportingLifeIngestor
        horse_ingestor = SportingLifeIngestor()
        horses = horse_ingestor.get_daily_runners()
        
        # Group by Race ID
        races_data = {}
        for horse in horses:
            rid = horse['race_id']
            if rid not in races_data:
                races_data[rid] = {'info': horse, 'runners': []}
            races_data[rid]['runners'].append(horse)
            
        for race_id, data in races_data.items():
            sample = data['info']
            runners = data['runners']
            
            # Check/Create Race
            race = db.query(Race).filter(Race.id == race_id).first()
            
            # Parse Race Time
            off_time = sample.get('off_time', datetime.now())
            if isinstance(off_time, str):
                 # Try to parse if string
                 try:
                     off_time = datetime.fromisoformat(off_time)
                 except:
                     pass

            if not race:
                race = Race(
                    id=race_id,
                    sport='Horse',
                    course=sample['course'],
                    off_time=off_time,
                    race_name=sample.get('race_name', f"{sample['time']} {sample['course']}"),
                    going=sample.get('going'),
                    distance=sample.get('distance')
                )
                db.add(race)
            else:
                 # Update fields if needed
                 race.going = sample.get('going')
                 race.distance = sample.get('distance')
                 # Clear old runners to refresh
                 db.query(Runner).filter(Runner.race_id == race_id).delete()
            
            db.commit()
            
            # Helper for Odds
            def parse_odds(odds_str):
                if not odds_str or odds_str == "N/A": return None
                try:
                    if '/' in odds_str:
                        num, den = map(int, odds_str.split('/'))
                        return (num / den) + 1.0 # Decimal odds
                    return float(odds_str)
                except:
                    return None
            
            # Helper for Weight (st-lbs)
            def parse_weight(weight_str):
                if not weight_str or '-' not in weight_str: return None
                try:
                    st, lbs = map(int, weight_str.split('-'))
                    return (st * 14) + lbs
                except:
                    return None

            for horse in runners:
                # Convert fields
                try:
                    p_rating = int(horse['official_rating']) if horse['official_rating'] and horse['official_rating'] != 'N/A' else None
                except: p_rating = None
                
                try:
                    p_age = int(horse['age']) if horse['age'] and horse['age'] != 'N/A' else None
                except: p_age = None
                
                decimal_odds = parse_odds(horse.get('forecast_price'))
                weight_lbs = parse_weight(horse.get('weight'))

                runner = Runner(
                    race_id=race_id,
                    name=horse['name'],
                    jockey=horse['jockey'],
                    weight_lbs=weight_lbs,
                    trainer=horse['trainer'],
                    form_string=horse['form_string'],
                    official_rating=p_rating,
                    age=p_age,
                    forecast_price=decimal_odds,
                    # Placeholder for prediction
                    win_probability=None,
                    insight_text=None
                )
                db.add(runner)
            db.commit()
        
        print(f"Ingested {len(horses)} horses across {len(races_data)} races.")

    except Exception as e:
        print(f"Error ingesting horses: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()

    print("Ingestion complete.")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
