import requests

url = "https://www.sportinglife.com/racing/racecards/2026-02-18/ludlow/racecard/903442/farm-and-garden-machinery-ltd-heavy-horsepower-maiden-hurdle-gbb-race"
headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}

try:
    print(f"Fetching {url}...")
    resp = requests.get(url, headers=headers)
    
    if resp.status_code == 200:
        with open("racecard_dump.html", "w", encoding="utf-8") as f:
            f.write(resp.text)
        print("✅ Saved racecard HTML to racecard_dump.html")
    else:
        print(f"Failed: {resp.status_code}")

except Exception as e:
    print(f"Error: {e}")
