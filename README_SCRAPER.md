# PARIS XIII Jersey Number Scraper

Python script to scrape all player jersey numbers used by PARIS XIII roller hockey team across all leagues from rolskanet.fr.

## How It Works

The scraper:
1. Navigates to rolskanet.fr match listing page
2. Uses the filter form to search for "PARIS XIII" matches
3. Extracts all match links from the filtered results
4. For each match:
   - Opens the match page
   - Clicks the "Composition" tab
   - Extracts player names and jersey numbers from PARIS XIII's roster
5. Exports all data to a CSV file with player name, jersey number, league, and match URL

## Requirements

- Python 3.7+
- Chrome browser installed
- ChromeDriver (automatically managed by Selenium 4.15+)

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

Or install Selenium directly:
```bash
pip install selenium
```

## Usage

Run the scraper:
```bash
python3.10 scrape_paris_xiii_jerseys.py
```

The script will:
- Open Chrome browser (visible by default)
- Filter for PARIS XIII matches
- Scrape all available matches
- Export data to `paris_xiii_jerseys_YYYYMMDD_HHMMSS.csv`
- Display a summary of all players and jersey numbers

## Output Format

The CSV file contains:
- `player_name`: Player's full name
- `jersey_number`: Jersey number used (numeric)
- `league`: Match or league information
- `match_url`: Source match URL for verification

Example:
```csv
player_name,jersey_number,league,match_url
LIMA Adilson,1,Match 125547,https://rolskanet.fr/sportif/live/125547
PONS Thomas,6,Match 125547,https://rolskanet.fr/sportif/live/125547
JUNG Gaspard,9,Match 125547,https://rolskanet.fr/sportif/live/125547
```

## Console Output

The scraper provides detailed progress output:
```
============================================================
PARIS XIII Jersey Number Scraper
============================================================
Navigating to: https://rolskanet.fr/sportif/synthese/rencontres/LH

Filtering for PARIS XIII matches...
Entering 'PARIS XIII' in team filter...
Clicking filter button...
Filter applied successfully!

Found 15 PARIS XIII matches

[1/15] Scraping: Match 125547
  Opening match page...
  Clicking Composition tab...
  Looking for PARIS XIII roster...
  Found PARIS XIII team section!
  Found 12 players in roster
    ✓ LIMA Adilson - N˚1
    ✓ PONS Thomas - N˚6
    ...
```

## Configuration

You can customize the scraper behavior:

### Run in Headless Mode (No Browser Window)
```python
scraper = ParisXIIIScraper(headless=True)
```

### Custom Output Filename
```python
scraper.export_to_csv(filename="my_custom_name.csv")
```

### Scrape Different Team
Modify the team name in the `main()` function or create a custom call:
```python
scraper = ParisXIIIScraper()
scraper.scrape_all_matches()
# Then manually call filter_team with a different name:
# scraper.filter_team("OTHER TEAM NAME")
```

## Troubleshooting

### "ChromeDriver not found"
- Selenium 4.15+ should auto-download ChromeDriver
- If issues persist, manually install from https://chromedriver.chromium.org/
- Ensure Chrome browser is installed

### "No matches found"
- Verify PARIS XIII has matches on rolskanet.fr for the current season
- Check if the filter input field ID has changed (currently "BEH8jxcrRw")
- Run in non-headless mode to see what's happening visually

### Script is Slow
- The scraper includes `time.sleep()` delays to allow JavaScript to load
- These delays are necessary for dynamic content
- Don't reduce them too much or the scraper may miss data

### No Data Extracted from Matches
- Check if the page structure has changed
- Run the diagnostic script to verify selectors:
  ```bash
  python3.10 diagnose_composition_tab.py
  ```
- Key selectors used:
  - Team input: `#BEH8jxcrRw`
  - Composition tab: `#effectif-tab`
  - Player cards: `.card.card-body.p-2.mb-1`
  - Jersey badge: `.badge.badge-light`

## Technical Details

### HTML Selectors Used

Based on rolskanet.fr structure as of 2026:

**Main Page:**
- Team filter input: `ID="BEH8jxcrRw"`
- Filter button: `//button[@type='submit' and contains(text(), 'Filtrer')]`
- Match links: `//a[contains(@href, '/sportif/live/')]`

**Match Page:**
- Composition tab: `ID="effectif-tab"`
- PARIS XIII header: `//h5[contains(text(), 'PARIS XIII')]`
- Team column: Parent `div[contains(@class, 'col-')]`
- Player cards: `.card.card-body.p-2.mb-1`
- Jersey number: `<span class="badge badge-light">N˚XX</span>`
- Player name: `<strong>` tag text (after badge)

### Data Deduplication

The scraper automatically:
- Removes duplicate player entries (same name + jersey)
- Tracks which matches each player appeared in
- Shows how many times each player was seen

## Notes

- The script runs with browser visible by default for transparency
- All delays (`time.sleep`) are necessary for JavaScript content to load
- Press `Ctrl+C` to interrupt - it will still save collected data
- The scraper is polite to the server (2-3 second delays between requests)

## Example Output

```
============================================================
SUMMARY
============================================================
  Total records: 45
  Unique players: 15
  Unique jersey numbers: 15
  Jersey numbers used: 1, 6, 7, 9, 14, 19, 21, 22, 24, 43, 48, 50, 53, 71, 90

============================================================
PLAYERS AND JERSEYS
============================================================
  N˚  1 - LIMA Adilson (seen in 3 match(es))
  N˚  6 - PONS Thomas (seen in 3 match(es))
  N˚  7 - FLOTTES Chloé (seen in 2 match(es))
  N˚  9 - JUNG Gaspard (seen in 3 match(es))
  ...
```

## Diagnostic Tools

Two diagnostic scripts are included to help troubleshoot issues:

### `diagnose_selectors.py`
Comprehensive analysis of both main page and match page structure.

### `diagnose_composition_tab.py`
Focused analysis of the Composition tab and player roster structure.

Run either to verify current page structure if the scraper stops working.
