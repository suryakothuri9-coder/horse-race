from bs4 import BeautifulSoup

def parse_racecard():
    with open("racecard_dump.html", "r", encoding="utf-8") as f:
        html = f.read()

    soup = BeautifulSoup(html, 'html.parser')
    
    # Use the more reliable runner container selector if possible, or stick to the one that worked
    runners = soup.find_all('div', class_=lambda x: x and 'Runner__StyledRunnerContainer' in x)
    print(f"Found {len(runners)} runners.")

    for i, runner in enumerate(runners):
        print(f"\n--- Runner {i+1} ---")
        
        # Name
        # Look for data-test-id="horse-name-link"
        name_tag = runner.find('a', attrs={"data-test-id": "horse-name-link"})
        if not name_tag:
             # Fallback
             name_tag = runner.find('a', class_=lambda x: x and 'Runner__StyledHorseName' in x)
        
        name = name_tag.text.strip() if name_tag else "N/A"
        print(f"Name: {name}")
        
        # Sub Info Parsing using data-test-id="horse-sub-info"
        sub_info_container = runner.find('div', attrs={"data-test-id": "horse-sub-info"})
        
        age = "N/A"
        weight = "N/A"
        jockey = "N/A"
        trainer = "N/A"
        or_rating = "N/A"

        if sub_info_container:
            # The text content is "|" separated
            # Age: 6|  Weight: 11-6|  J: Jonjo O'Neill Jr.|  T: J & A O'Neill
            full_text = sub_info_container.get_text("|", strip=True) 
            # Note: get_text with separator might introduce extra pipes if divs are nested, 
            # but here it seems they are spans/anchors.
            
            # Using the dumped text from previous run:
            # Age: 6||  Weight: 11-6|||J:|Jonjo O'Neill Jr.|||T:|J & A O'Neill |
            
            parts = full_text.split('|')
            next_is_jockey = False
            next_is_trainer = False
            next_is_or = False

            for part in parts:
                part = part.strip()
                if not part: continue
                
                if "Age:" in part:
                    age = part.replace("Age:", "").strip()
                elif "Weight:" in part:
                    weight = part.replace("Weight:", "").strip()
                
                # J/T/OR seem to be labels followed by values in next split or same split?
                # Based on previous output: "J:", "Jonjo O'Neill Jr." are separate parts
                elif part == "J:":
                    next_is_jockey = True
                elif next_is_jockey:
                    jockey = part
                    next_is_jockey = False
                
                elif part == "T:":
                    next_is_trainer = True
                elif next_is_trainer:
                    trainer = part
                    next_is_trainer = False
                
                elif part == "OR:":
                    next_is_or = True
                elif next_is_or:
                    or_rating = part
                    next_is_or = False
                
                # Check for combined cases just in case
                elif "J:" in part and not next_is_jockey: # e.g. "J: Name"
                     jockey = part.replace("J:", "").strip()
                elif "T:" in part and not next_is_trainer:
                     trainer = part.replace("T:", "").strip()
                elif "OR:" in part and not next_is_or:
                     or_rating = part.replace("OR:", "").strip()

        print(f"  > Age: {age}")
        print(f"  > Weight: {weight}")
        print(f"  > Jockey: {jockey}")
        print(f"  > Trainer: {trainer}")
        print(f"  > OR: {or_rating}")

        # Form
        form = "N/A"
        form_btn = runner.find(attrs={"data-test-id": "show-form"})
        if form_btn:
             form = form_btn.get_text(strip=True).replace("Form:", "").strip()
        print(f"Form: {form}")
        
        # Odds
        odds_wrapper = runner.find(attrs={"data-test-id": "betting-odds-wrapper"})
        odds = "N/A"
        if odds_wrapper:
            odds = odds_wrapper.get_text(strip=True)
        print(f"Odds: {odds}")

if __name__ == "__main__":
    parse_racecard()
