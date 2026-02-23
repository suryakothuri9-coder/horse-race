import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re

class SportingLifeIngestor:
    """
    Scrapes race data from Sporting Life.
    """
    BASE_URL = "https://www.sportinglife.com"
    
    def get_daily_runners(self):
        """
        Orchestrates scraping for today's races.
        Returns a list of runner dictionaries.
        """
        print("🌍 Connecting to Sporting Life Racecards...")
        races = self._get_races_from_summary()
        print(f"📍 Found {len(races)} races across all meetings.")
        
        all_runners = []
        
        for i, race in enumerate(races):
            print(f"  > Scraping [{i+1}/{len(races)}] {race['time']} {race['course']}...")
            try:
                race_data = self._scrape_race_card(race['url'])
                if race_data and race_data.get('runners'):
                     for runner in race_data['runners']:
                         # Merge race info
                         # Parse time from string "HH:MM"
                         race_dt = datetime.now()
                         try:
                             parts = race['time'].split(':')
                             if len(parts) == 2:
                                 now = datetime.now()
                                 race_dt = now.replace(hour=int(parts[0]), minute=int(parts[1]), second=0, microsecond=0)
                         except: pass

                         runner.update({
                             'race_id': race['id'],
                             'course': race['course'],
                             'time': race['time'],
                             'off_time': race_dt,
                             'race_name': race['name'],
                             'distance': race_data.get('distance', 'Unknown'),
                             'going': race_data.get('going', 'Unknown'),
                             'sport': 'Horse'
                         })
                         all_runners.append(runner)
            except Exception as e:
                print(f"    ❌ Failed to scrape race: {e}")
        
        print(f"✅ Scraped {len(all_runners)} runners total.")
        return all_runners

    def _get_races_from_summary(self):
        """
        Scrapes /racing/racecards to find ALL races for the day.
        """
        url = f"{self.BASE_URL}/racing/racecards"
        all_races = []
        
        try:
            resp = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
            soup = BeautifulSoup(resp.content, 'html.parser')
            
            # Find all meeting wrappers
            # Class contains 'MeetingSummary__MeetingWrapper'
            meeting_wrappers = soup.find_all(attrs={"class": lambda x: x and 'MeetingSummary__MeetingWrapper' in x})
            
            for wrapper in meeting_wrappers:
                # Extract Course Name
                course_elem = wrapper.find(attrs={"data-test-id": "course-name"})
                course_name = course_elem.get_text(strip=True) if course_elem else "Unknown"
                
                # Extract Races in this meeting
                # Look for race links
                # Usually in 'MeetingSummary__LineWrapper'
                race_rows = wrapper.find_all(attrs={"class": lambda x: x and 'MeetingSummary__LineWrapper' in x})
                
                for row in race_rows:
                    a_tag = row.find('a', href=True)
                    if not a_tag: continue
                    
                    href = a_tag['href']
                    # Clean URL
                    full_url = self.BASE_URL + href
                    
                    # Extract Time
                    time_elem = row.find(attrs={"class": lambda x: x and 'MeetingSummary__RaceTime' in x})
                    time_text = time_elem.get_text(strip=True) if time_elem else "00:00"
                    
                    # Extract Race Name
                    name_elem = row.find(attrs={"data-test-id": "racecard-meeting-race-name"})
                    race_name = name_elem.get_text(strip=True) if name_elem else "Race"
                    
                    # ID
                    # .../racecard/ID/slug
                    race_id = href.split('/')[6] if len(href.split('/')) > 6 else "unknown"

                    all_races.append({
                        'id': race_id,
                        'course': course_name,
                        'time': time_text,
                        'name': race_name,
                        'url': full_url
                    })

        except Exception as e:
            print(f"❌ Error fetching summary page: {e}")
            
        return all_races

    def _scrape_race_card(self, race_url):
        # ... (Same as before, but ensure it handles parsing correctly)
        runners = []
        distance = "Unknown"
        going = "Unknown"
        
        try:
            resp = requests.get(race_url, headers={'User-Agent': 'Mozilla/5.0'})
            soup = BeautifulSoup(resp.content, 'html.parser')
            
            # Meta Info - Use the structure from racecard_dump.html if needed
            # For now, generic or what we had
            summary_div = soup.find('div', class_=lambda x: x and 'RacingRacecardSummary__StyledWrapper' in x)
            if summary_div:
                text = summary_div.get_text("|", strip=True)
                parts = text.split('|')
                for p in parts:
                    p = p.strip()
                    if 'm' in p and 'f' in p: distance = p
                    if "Going:" in p: going = p.replace("Going:", "").strip()
            
            # Runners
            runner_divs = soup.find_all('div', class_=lambda x: x and 'Runner__StyledRunnerContainer' in x)
            
            for runner in runner_divs:
                # Name
                name_tag = runner.find('a', attrs={"data-test-id": "horse-name-link"})
                if not name_tag: name_tag = runner.find('a', class_=lambda x: x and 'Runner__StyledHorseName' in x)
                name = name_tag.text.strip() if name_tag else "N/A"
                
                # Sub Info
                sub_info = runner.find('div', attrs={"data-test-id": "horse-sub-info"})
                age, weight, jockey, trainer, or_rating = "N/A", "N/A", "N/A", "N/A", "N/A"
                
                if sub_info:
                    full_text = sub_info.get_text("|", strip=True)
                    parts = full_text.split('|')
                    
                    next_is_jockey = False
                    next_is_trainer = False
                    next_is_or = False
                    
                    for part in parts:
                        part = part.strip()
                        if "Age:" in part: age = part.replace("Age:", "").strip()
                        elif "Weight:" in part: weight = part.replace("Weight:", "").strip()
                        elif part == "J:": next_is_jockey = True
                        elif next_is_jockey: 
                            jockey = part
                            next_is_jockey = False
                        elif part == "T:": next_is_trainer = True
                        elif next_is_trainer: 
                            trainer = part
                            next_is_trainer = False
                        elif part == "OR:": next_is_or = True
                        elif next_is_or: 
                            or_rating = part
                            next_is_or = False
                
                # Form
                form_btn = runner.find(attrs={"data-test-id": "show-form"})
                form = form_btn.get_text(strip=True).replace("Form:", "").strip() if form_btn else "N/A"
                
                # Odds
                odds_wrapper = runner.find(attrs={"data-test-id": "betting-odds-wrapper"})
                odds = odds_wrapper.get_text(strip=True) if odds_wrapper else "N/A"
                
                runners.append({
                    'name': name,
                    'age': age,
                    'weight': weight,
                    'jockey': jockey,
                    'trainer': trainer,
                    'official_rating': or_rating,
                    'form_string': form,
                    'forecast_price': odds
                })
                
        except Exception as e:
            print(f"Error scraping card {race_url}: {e}")
            return None
            
        return {
            'distance': distance,
            'going': going,
            'runners': runners
        }
