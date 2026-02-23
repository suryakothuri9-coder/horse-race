import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

USERNAME = os.getenv("RACING_API_USERNAME")
PASSWORD = os.getenv("RACING_API_PASSWORD")

if not USERNAME or not PASSWORD:
    print("❌ No credentials found in environment.")
    exit(1)

print(f"✅ Found credentials for user: {USERNAME}")

url = "https://api.theracingapi.com/v1/racecards"
params = {"date": "today"}

try:
    response = requests.get(url, params=params, auth=(USERNAME, PASSWORD))
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ API Success! Found {len(data.get('races', []))} races.")
        
        if data.get('races'):
            first_race = data['races'][0]
            print("\n--- Example Race ---")
            print(json.dumps(first_race, indent=2))
    else:
        print(f"❌ API Failed: {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"❌ Request Error: {e}")
