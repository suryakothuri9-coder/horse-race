import requests
import os
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

class RacingDataIngestor:
    """
    Base class for fetching racing data from The Racing API.
    Handles authentication and common request logic.
    """
    def __init__(self, username=None, password=None):
        self.username = username or os.getenv("RACING_API_USERNAME")
        self.password = password or os.getenv("RACING_API_PASSWORD")
        self.base_url = "https://api.theracingapi.com/v1"
        
        # Allow running without key for development/mocking
        if not self.username or not self.password:
             print("⚠️ Warning: Running in Mock Mode (Missing Credentials)")

    def _make_request(self, endpoint, params=None, sport="horse"):
        """
        Internal method to make GET requests to the API.
        """
        url = f"{self.base_url}/{endpoint}"
        params = params or {}
        
        # The Racing API usually takes authentication via Basic Auth or Query param. 
        # Using Basic Auth as per standard documentation for reliable providers.
        try:
            if not self.username or not self.password:
                print("⚠️ No Credentials found. Using MOCK data mode.")
                from .mock_data import MockRacingData
                # Guess sport based on context or random for base
                return MockRacingData.generate_racecard(sport=sport)

            response = requests.get(url, params=params, auth=(self.username, self.password))
            
            if response.status_code == 401 or response.status_code == 403:
                 error_msg = response.json().get('detail', 'Unauthorized')
                 if "Basic Plan required" in error_msg:
                     print(f"⚠️  Plan Restriction: {error_msg}")
                     print(f"✅ Credentials are CORRECT (Username/Password work)")
                     print(f"ℹ️  To get live data, you need to subscribe to the 'Basic Plan' (£27.99/mo).")
                 else:
                     print(f"❌ AUTH ERROR: {error_msg}")
                     
                 print("⚠️ Switching to MOCK DATA Mode so you can use the app immediately.")
                 from .mock_data import MockRacingData
                 return MockRacingData.generate_racecard(sport=sport)
                 
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data from {endpoint}: {e}")
            return None

    def get_racecards(self, date=None, sport="horse"):
        """
        Fetch racecards for a specific date (YYYY-MM-DD).
        """
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
            
        return self._make_request("racecards", {"date": date}, sport=sport)

    def get_results(self, date=None):
        """
        Fetch results for a specific date.
        """
        if not date:
            # Default to yesterday for results
            date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            
        return self._make_request("results", {"date": date})
