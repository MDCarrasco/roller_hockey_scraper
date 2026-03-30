# Roller Hockey Jersey Number Scraper

Python script to scrape player jersey numbers used by roller hockey teams across all leagues from rolskanet.fr.

**⚠️ CURRENT STATUS: Player extraction needs fixing**
- ✅ Successfully finds and navigates to matches (tested: 42 matches found)
- ✅ Multi-league and category filtering working
- ✅ Tab management and navigation implemented
- ❌ Player roster extraction returning 0 players (CSS selector issue)

**Next step:** Run `diagnose_composition_tab.py` to identify correct player card selector

## How It Works

The scraper:
1. Navigates to rolskanet.fr match listing page
2. Uses the filter form to search for a specific team's matches
3. Iterates through all league/category combinations:
   - **11 - LIGUE REGIONALE ILE DE FRANCE**: All categories (Loisirs, PN, REGIO, U11-U20)
   - **FFRS - FEDERATION FRANCAISE DE ROLLER ET SKATEBOARD**: Nationale 1, 2, 3
4. For each filter combination (Poule × Journée × Phase):
   - Applies filters and extracts match links
   - Handles dynamic tab management (closes stale tabs)
5. For each match:
   - Opens the match page
   - Clicks the "Composition" tab
   - Extracts jersey numbers from team's roster
6. Exports all data to a CSV file with jersey number, league, and match URL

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
- Filter for matches across all configured leagues
- Scrape all available matches
- Export data to `paris_xiii_jerseys_YYYYMMDD_HHMMSS.csv`
- Display a summary of jersey numbers found

## Output Format

The CSV file contains:
- `player_name`: Player identifier
- `jersey_number`: Jersey number used (numeric)
- `league`: Match or league information
- `match_url`: Source match URL for verification

Example:
```csv
player_name,jersey_number,league,match_url
Player A,1,IDF - PN Match 125547,https://rolskanet.fr/sportif/live/125547
Player B,6,IDF - PN Match 125547,https://rolskanet.fr/sportif/live/125547
Player C,9,IDF - REGIO Match 125548,https://rolskanet.fr/sportif/live/125548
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
Modify the team name in the `main()` function:
```python
# Change "PARIS XIII" to your team name
scraper.filter_team("YOUR TEAM NAME")
```

## Troubleshooting

### "ChromeDriver not found"
- Selenium 4.15+ should auto-download ChromeDriver
- If issues persist, manually install from https://chromedriver.chromium.org/
- Ensure Chrome browser is installed

### "No matches found"
- Verify the team has matches on rolskanet.fr for the current season
- Run in non-headless mode to see what's happening visually
- Check browser console for JavaScript errors

### Script is Slow
- The scraper includes `time.sleep()` delays to allow JavaScript to load
- These delays are necessary for dynamic content
- Don't reduce them too much or the scraper may miss data

### ⚠️ **No Data Extracted from Matches (CURRENT ISSUE)**

**Problem:** Script finds matches but extracts 0 players from all rosters.

**Diagnosis:**
```bash
python3.10 diagnose_composition_tab.py
```

This will open a match page and dump the HTML structure of the Composition tab, showing:
- Current player card structure
- Jersey number format
- Player name location

**Known Issue:** The CSS selector `.card.card-body.p-2.mb-1` on line 950-951 of the main scraper does not match the current website HTML structure.

**Fix:** After running the diagnostic:
1. Identify the correct CSS selector for player cards
2. Update line 950-951 in `scrape_paris_xiii_jerseys.py`
3. Update line 964 for jersey badge selector if needed
4. Test extraction on a single match first

## Technical Details

### HTML Selectors Used

Based on rolskanet.fr structure as of March 2026:

**Main Page:**
- Team filter input: `input[placeholder*='quipe']` (placeholder-based, IDs are random)
- Filter button: `//button[@type='submit' and contains(text(), 'Filtrer')]`
- Match links: `//a[contains(@href, '/sportif/live/')]`

**Match Page:**
- Composition tab: `ID="effectif-tab"`
- Team header: `//h5[contains(text(), 'TEAM_NAME')]`
- Team column: Parent `div[contains(@class, 'col-')]`
- **Player cards: `.card.card-body.p-2.mb-1` ⚠️ NEEDS VERIFICATION**
- **Jersey badge: `.badge.badge-light` ⚠️ NEEDS VERIFICATION**
- Jersey number pattern: `N˚XX` or `N°XX`

### Multi-Level Filtering

The scraper handles complex filter combinations:
1. **League selector** (index 1): Selected via multiselect dropdown
2. **Category selector** (index 2): Filtered per league
3. **Poule filter**: Multiselect input (e.g., "POULE A", "POULE B")
4. **Journée filter**: Multiselect input (e.g., "Journée 1" to "Journée 10")
5. **Phase filter**: Multiselect input (e.g., season phases)
6. **Team text input**: Searches for specific team name
7. **Date range**: Cleared to get all matches (past and future)

### Tab Management

The scraper handles unexpected browser tabs:
- Detects tabs that open during form interactions
- Extracts match links from tabs before closing them
- Maintains focus on the main filter page
- Known issue: Match 111483 sometimes auto-opens (handled automatically)

### Data Deduplication

The scraper automatically:
- Removes duplicate entries (same player + jersey)
- Tracks which matches each player appeared in
- Shows frequency statistics per player

## Notes

- The script runs with browser visible by default for transparency
- All delays (`time.sleep`) are necessary for JavaScript content to load
- Press `Ctrl+C` to interrupt - it will attempt to save collected data
- The scraper is polite to the server (2-3 second delays between requests)
- **Privacy:** Consider anonymizing player data in outputs for public repositories

## Expected Output (When Working)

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
  N˚  1 - Player A (seen in 3 match(es))
  N˚  6 - Player B (seen in 3 match(es))
  N˚  7 - Player C (seen in 2 match(es))
  N˚  9 - Player D (seen in 3 match(es))
  ...
```

## Diagnostic Tools

Two diagnostic scripts are included to help troubleshoot issues:

### `diagnose_selectors.py`
Comprehensive analysis of both main page and match page structure.
- Inspects all input fields, buttons, and form elements
- Identifies filter dropdowns and multiselects
- Locates match result links

### `diagnose_composition_tab.py`
**⚠️ USE THIS FIRST** - Focused analysis of the Composition tab and player roster structure.
- Opens a specific match page (111483 or 125547)
- Clicks Composition tab
- Dumps full HTML structure
- Shows all divs, cards, and player data elements
- Identifies jersey number format and location

Run the diagnostic to see actual page structure:
```bash
python3.10 diagnose_composition_tab.py
# Browser will open and pause - check the terminal output
# Look for the correct CSS selector for player cards
```

## Development Status

**Last Updated:** March 2026

**Completed:**
- ✅ Multi-league filtering (IDF + FFRS)
- ✅ Category iteration (all categories)
- ✅ Poule/Journée/Phase filter combinations
- ✅ Tab management for dynamic page behavior
- ✅ Match link extraction (42 matches successfully found)
- ✅ Match page navigation
- ✅ Composition tab clicking

**TODO:**
- ❌ Fix player roster extraction (selector update needed)
- ⏸️ Test FFRS Nationale categories (selector not found - may not exist)
- ⏸️ Handle matches without composition data (upcoming matches)

## License

This is a web scraping tool for personal/research use. Please respect the terms of service of rolskanet.fr and use responsibly. Do not overload their servers or use scraped data for commercial purposes without permission.
