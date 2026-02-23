import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add root to path
sys.path.append(os.getcwd())

from src.db.database import Base, init_db, Runner, Race

# DB Config
DB_FILE = "race_data.db"

def rebuild_db():
    if os.path.exists(DB_FILE):
        print(f"Removing old {DB_FILE}...")
        os.remove(DB_FILE)
    
    print("Initializing new DB...")
    # Re-import init_db to ensure it binds to the file? 
    # src.db.database creates engine at module level. 
    # If we deleted the file, the engine might need to reconnect or just create it.
    init_db()
    print("DB Initialized.")

def run_manual_ingestion():
    # Setup session
    engine = create_engine(f'sqlite:///{DB_FILE}')
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    print("Triggering Ingestion Logic...")
    
    # We can import run_ingestion from main, but main imports fastapi stuff which might cause issues/side-effects?
    # Let's import it and try.
    try:
        from main import run_ingestion
        run_ingestion(session)
    except Exception as e:
        print(f"Failed to run ingestion from main: {e}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

def run_analysis():
    print("Triggering Race Analysis...")
    engine = create_engine(f'sqlite:///{DB_FILE}')
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    from src.models.analyst import RaceAnalyst
    analyst = RaceAnalyst()
    
    try:
        races = session.query(Race).all()
        print(f"Analyzing {len(races)} races...")
        
        for race in races:
            # Get runners as dicts (Analyst expects dicts currently)
            runners = session.query(Runner).filter_by(race_id=race.id).all()
            if not runners: continue
            
            runner_dicts = []
            for r in runners:
                runner_dicts.append({
                    'id': r.id,
                    'name': r.name,
                    'form': r.form_string,
                    'official_rating': r.official_rating,
                    'jockey': r.jockey,
                    'trainer': r.trainer,
                    'days_since_last_run': r.last_run_days,
                    'weight_lbs': r.weight_lbs
                })
            
            # Context
            context = {
                'distance': race.distance,
                'going': race.going,
                'type': race.sport
            }
            
            # Analyze
            results = analyst.analyze_race(runner_dicts, context)
            
            # Update DB
            for res in results:
                # Find runner by ID
                r = next((x for x in runners if x.id == res['id']), None)
                if r:
                    r.win_probability = res['win_probability']
                    r.predicted_rank = res['predicted_rank']
                    r.insight_text = res['insight_text']
        
        session.commit()
        print("✅ Analysis Complete. Probabilities updated.")
        
    except Exception as e:
        print(f"Analysis failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

def inspect_results():
    engine = create_engine(f'sqlite:///{DB_FILE}')
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    races = session.query(Race).all()
    print(f"\n--- Inspection ---")
    print(f"Races: {len(races)}")
    
    runners = session.query(Runner).filter(Runner.official_rating.isnot(None)).all()
    print(f"Runners with OR: {len(runners)}")
    
    # Check predictions
    predicted = session.query(Runner).filter(Runner.win_probability > 0).first()
    if predicted:
        print(f"Sample Prediction: {predicted.name} | Prob: {predicted.win_probability}% | Insight: {predicted.insight_text}")
    else:
        print("⚠️ No predictions found!")
    
    session.close()

if __name__ == "__main__":
    rebuild_db()
    run_manual_ingestion()
    run_analysis()
    inspect_results()
