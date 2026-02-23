from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.db.database import Runner, Race, Base

# Setup DB
engine = create_engine('sqlite:///race_data.db')
SessionLocal = sessionmaker(bind=engine)
session = SessionLocal()

def inspect_db():
    print("--- Inspecting Database ---")
    
    # Check Races
    races = session.query(Race).all()
    print(f"Found {len(races)} races.")
    for r in races[:3]:
        print(f"Race: {r.id} | {r.course} | {r.off_time} | Runners: {len(r.runners)}")

    # Check Runners
    runners = session.query(Runner).limit(5).all()
    print(f"\n--- Runners Sample ({len(runners)}) ---")
    for r in runners:
        print(f"Runner: {r.name}")
        print(f"  ID: {r.id}")
        print(f"  Race ID: {r.race_id}")
        print(f"  OR: {r.official_rating}")
        print(f"  Odds: {r.forecast_price}")
        print(f"  Form: {r.form_string}")
        print(f"  Jockey: {r.jockey}")
        print(f"  Trainer: {r.trainer}")
        print("-" * 20)
        
if __name__ == "__main__":
    inspect_db()
