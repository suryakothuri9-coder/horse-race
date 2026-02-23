from src.data.ingestor_base import RacingDataIngestor
import os

def test_auth():
    print("Testing Authentication...")
    
    # Check if env vars are loaded
    user = os.getenv("RACING_API_USERNAME")
    if not user:
        print("❌ Error: RACING_API_USERNAME not found in environment.")
        return

    ingestor = RacingDataIngestor()
    
    # Try to fetch racecards (lightweight request)
    print(f"Attempting to fetch racecards for today with user: {user[:4]}***")
    data = ingestor.get_racecards()
    
    if data:
        print("✅ SUCCESS! Connected to API and fetched data.")
        if 'races' in data:
            print(f"Found {len(data['races'])} races.")
    else:
        print("❌ FAILED. Could not fetch data. Check credentials.")

if __name__ == "__main__":
    test_auth()
