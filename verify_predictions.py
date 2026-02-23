from src.data.horses.ingestor import HorseRacingIngestor
from src.data.greyhounds.ingestor import GreyhoundIngestor

def test_pipeline():
    print("Testing Ingestion Pipeline with Predictions...")
    
    # 1. Test Horses
    print("--- Horses ---")
    horse_ingestor = HorseRacingIngestor() # Will use Mock Data
    runners = horse_ingestor.get_daily_runners()
    
    if not runners:
        print("No runners found (Mock data missing?)")
    else:
        first_runner = runners[0]
        print(f"Sample Runner: {first_runner.get('horse_name')}")
        print(f"Prediction: {first_runner.get('win_probability')}")
        print(f"Insight: {first_runner.get('insight_text')}")
        
        assert 'win_probability' in first_runner, "Missing win_probability in Horse data"
        assert 'insight_text' in first_runner, "Missing insight_text in Horse data"

    # 2. Test Greyhounds
    print("\n--- Greyhounds ---")
    dog_ingestor = GreyhoundIngestor()
    runners = dog_ingestor.get_daily_runners()
    
    if not runners:
        print("No runners found")
    else:
        first_runner = runners[0]
        print(f"Sample Dog: {first_runner.get('dog_name')}")
        print(f"Prediction: {first_runner.get('win_probability')}")
        
        assert 'win_probability' in first_runner, "Missing win_probability in Greyhound data"

    print("\nPipeline Verification Passed!")

if __name__ == "__main__":
    test_pipeline()
