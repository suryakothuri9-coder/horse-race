import random
from datetime import datetime, timedelta

class MockRacingData:
    """
    Generates realistic mock data for UK Horse and Greyhound racing.
    Used when no API key is provided.
    """
    
    UK_HORSE_TRACKS = ["Ascot", "Kempton", "Cheltenham", "Newmarket", "Goodwood", "York"]
    UK_GREYHOUND_TRACKS = ["Romford", "Wimbledon", "Sheffield", "Nottingham", "Hove"]
    
    HORSE_NAMES = ["Red Rum", "Frankel", "Tiger Roll", "Desert Orchid", "Kauto Star", "Denman", "Best Mate"]
    JOCKEYS = ["Frankie Dettori", "Ryan Moore", "Paul Townend", "Harry Cobden", "Rachael Blackmore"]
    TRAINERS = ["Willie Mullins", "Paul Nicholls", "Nicky Henderson", "Aidan O'Brien"]
    
    DOG_NAMES = ["Ballyregan Bob", "Westmead Hawk", "Mick The Miller", "Rapid Ranger", "Patricia's Hope"]
    
    @staticmethod
    def generate_racecard(sport="horse", date=None):
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
            
        races = []
        # Generate 2 Horse Meetings and 2 Greyhound Meetings
        meetings = []
        if sport == "horse":
            meetings = random.sample(MockRacingData.UK_HORSE_TRACKS, 2)
        else:
            meetings = random.sample(MockRacingData.UK_GREYHOUND_TRACKS, 2)

        start_time_base = datetime.strptime(f"{date} 13:00", "%Y-%m-%d %H:%M")
        
        for track_idx, track in enumerate(meetings):
            # Offset start time for different tracks
            track_start = start_time_base + timedelta(minutes=15 * track_idx)
            
            # 6 races per meeting
            for i in range(6):
                race_time = (track_start + timedelta(minutes=30*i)).strftime("%H:%M")
                race_id = f"{date.replace('-', '')}_{track.replace(' ', '')}_{i+1}"
                
                runners = []
                num_runners = 8 if sport == "horse" else 6
                names = MockRacingData.HORSE_NAMES if sport == "horse" else MockRacingData.DOG_NAMES
                
                for j in range(num_runners):
                    runner = {
                        "id": j+1,
                        "name": f"{random.choice(names)} {random.randint(1, 99)}",
                        "trainer": random.choice(MockRacingData.TRAINERS),
                        "form": "".join(random.choices(["1", "2", "3", "0", "-"], k=5))
                    }
                    
                    if sport == "horse":
                        runner["jockey"] = random.choice(MockRacingData.JOCKEYS)
                        runner["weight_lbs"] = random.randint(140, 160)
                        runner["days_since_last_run"] = random.randint(3, 120)
                        runner["course_winner"] = random.choice([True, False, False])
                        runner["distance_winner"] = random.choice([True, False])
                    else:
                        runner["trap"] = j + 1
                        runner["grade"] = random.choice(["A1", "A2", "A3"])
                        
                    runners.append(runner)
                    
                races.append({
                    "race_id": race_id,
                    "course": track,
                    "off_time": race_time,
                    "runners": runners
                })
            
        return {"races": races}
