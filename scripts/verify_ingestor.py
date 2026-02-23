from src.data.sporting_life.ingestor import SportingLifeIngestor

def test_ingestor():
    ingestor = SportingLifeIngestor()
    print("Testing SportingLifeIngestor...")
    
    # 1. Test Race Discovery (Summary Page)
    print("\n--- Fetching All Races from Summary ---")
    races = ingestor._get_races_from_summary()
    print(f"Found {len(races)} races.")
    
    if not races:
        print("❌ No races found. Aborting.")
        return

    # Group by meeting for display
    meetings = {}
    for r in races:
        m = r['course']
        if m not in meetings: meetings[m] = []
        meetings[m].append(r)
        
    for m, m_races in list(meetings.items())[:3]:
        print(f"  Meeting: {m} ({len(m_races)} races)")
        for r in m_races[:2]:
             print(f"    - {r['time']} {r['name']} (ID: {r['id']})")

    # 2. Test Race Card Scraping for first race
    print("\n--- Scraping First Race Card ---")
    first_race = races[0]
    print(f"Scraping: {first_race['url']}")
    data = ingestor._scrape_race_card(first_race['url'])
    
    if data:
        print(f"Race Distance: {data.get('distance')}")
        print(f"Going: {data.get('going')}")
        print(f"Runners Found: {len(data.get('runners', []))}")
        
        for runner in data.get('runners', [])[:3]:
            print(f"  > {runner['name']} ({runner['forecast_price']}) Form: {runner['form']} OR: {runner['official_rating']} Jockey: {runner['jockey']}")
    else:
        print("❌ Failed to scrape race card.")

if __name__ == "__main__":
    test_ingestor()
