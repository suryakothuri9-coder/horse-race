from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.db.database import Race, Runner

def verify_normalization():
    print("Verifying Prediction Normalization (Direct DB)...")
    
    engine = create_engine('sqlite:///race_data.db')
    Session = sessionmaker(bind=engine)
    session = Session()
    
    races = session.query(Race).all()
    print(f"Found {len(races)} races in DB.")
    
    if not races:
        print("No races found! Ingestion failed?")
        return
    
    # Check only last 2 races to avoid spam
    for race in races[-2:]:
        total_prob = 0
        runners = session.query(Runner).filter(Runner.race_id == race.id).all()
        
        print(f"\nRace: {race.race_name} ({len(runners)} runners)")
        for runner in runners:
            prob = runner.win_probability or 0
            # Simplify output
            print(f"  - {runner.name}: {prob:.4f}")
            total_prob += prob
            
        print(f"  > Total Probability: {total_prob:.4f}")
        
        if abs(total_prob - 1.0) > 0.05 and len(runners) > 0:
            print("  ⚠️ WARNING: Probabilities do not sum to ~1.0")
        else:
            print("  ✅ Access Normalization Verified")

if __name__ == "__main__":
    verify_normalization()
