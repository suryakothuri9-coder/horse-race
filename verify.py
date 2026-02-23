from fastapi.testclient import TestClient
from main import app
from src.db.database import init_db
import sys
import os

# Explicitly init DB for testing purposes to ensure tables exist
if os.path.exists("race_data.db"):
    os.remove("race_data.db") # Clean slate
init_db()

def run_tests():
    with TestClient(app) as client:
        print("Testing Root Endpoint...")
        response = client.get("/")
        if response.status_code != 200:
            print(f"FAILED: / returned {response.status_code}")
            sys.exit(1)
        print("PASSED: / returned 200")

        print("Testing Races API...")
        response = client.get("/api/races")
        if response.status_code != 200:
            print(f"FAILED: /api/races returned {response.status_code}")
            sys.exit(1)
        print("PASSED: /api/races returned 200")
        print(f"Data: {response.json()}")

if __name__ == "__main__":
    print("Running Verification Tests...")
    run_tests()
    print("All tests passed!")
