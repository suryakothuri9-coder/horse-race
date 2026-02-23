import requests
from bs4 import BeautifulSoup

# URL to inspect - Ludlow Meeting
url = "https://www.sportinglife.com/racing/racecards/2026-02-18/ludlow"

# Output file
output_file = "meeting_dump.html"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

try:
    print(f"Fetching {url}...")
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(response.text)
        
    print(f"Successfully saved HTML to {output_file}")
    
    # Quick peak at potential race links
    soup = BeautifulSoup(response.text, 'html.parser')
    links = []
    for a in soup.find_all('a', href=True):
        if '/racing/racecards/' in a['href'] and 'ludlow' in a['href']:
            links.append(a['href'])
            
    print(f"Found {len(links)} potential race links containing 'ludlow'.")
    print(f"Samples: {links[:5]}")
    
except requests.exceptions.RequestException as e:
    print(f"Error fetching URL: {e}")
