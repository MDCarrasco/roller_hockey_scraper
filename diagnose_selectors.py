#!/usr/bin/env python3
"""
Diagnostic script to identify HTML selectors on rolskanet.fr
This will help us find the correct elements for scraping
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys


def diagnose_main_page():
    """Diagnose the main matches page with filters"""
    print("=" * 70)
    print("DIAGNOSING MAIN PAGE: https://rolskanet.fr/sportif/synthese/rencontres/LH")
    print("=" * 70)

    options = Options()
    # options.add_argument("--headless")  # Comment out to see browser
    driver = webdriver.Chrome(options=options)

    try:
        driver.get("https://rolskanet.fr/sportif/synthese/rencontres/LH")
        print("\nWaiting for page to load...")
        time.sleep(5)  # Wait for JavaScript to load

        print("\n" + "-" * 70)
        print("LOOKING FOR FILTER ELEMENTS")
        print("-" * 70)

        # Try to find input fields
        inputs = driver.find_elements(By.TAG_NAME, "input")
        print(f"\nFound {len(inputs)} input elements:")
        for i, inp in enumerate(inputs[:10]):  # Show first 10
            try:
                input_type = inp.get_attribute("type")
                input_name = inp.get_attribute("name")
                input_id = inp.get_attribute("id")
                input_placeholder = inp.get_attribute("placeholder")
                input_class = inp.get_attribute("class")

                print(f"  Input {i+1}:")
                print(f"    Type: {input_type}")
                print(f"    Name: {input_name}")
                print(f"    ID: {input_id}")
                print(f"    Placeholder: {input_placeholder}")
                print(f"    Class: {input_class}")
            except:
                pass

        # Try to find select dropdowns
        selects = driver.find_elements(By.TAG_NAME, "select")
        print(f"\nFound {len(selects)} select elements:")
        for i, sel in enumerate(selects):
            try:
                select_name = sel.get_attribute("name")
                select_id = sel.get_attribute("id")
                select_class = sel.get_attribute("class")

                print(f"  Select {i+1}:")
                print(f"    Name: {select_name}")
                print(f"    ID: {select_id}")
                print(f"    Class: {select_class}")

                # Get options
                options = sel.find_elements(By.TAG_NAME, "option")
                print(f"    Options ({len(options)}):")
                for opt in options[:5]:  # Show first 5
                    print(f"      - {opt.text}")
            except:
                pass

        # Try to find buttons
        buttons = driver.find_elements(By.TAG_NAME, "button")
        print(f"\nFound {len(buttons)} button elements:")
        for i, btn in enumerate(buttons[:10]):  # Show first 10
            try:
                btn_text = btn.text
                btn_class = btn.get_attribute("class")
                btn_type = btn.get_attribute("type")

                if btn_text or "filter" in btn_class.lower() if btn_class else False:
                    print(f"  Button {i+1}:")
                    print(f"    Text: {btn_text}")
                    print(f"    Class: {btn_class}")
                    print(f"    Type: {btn_type}")
            except:
                pass

        # Look for elements containing "filter" or "search"
        print("\n" + "-" * 70)
        print("ELEMENTS CONTAINING 'FILTER' OR 'SEARCH'")
        print("-" * 70)

        filter_elements = driver.find_elements(By.XPATH, "//*[contains(@class, 'filter') or contains(@class, 'search') or contains(@id, 'filter') or contains(@id, 'search')]")
        print(f"\nFound {len(filter_elements)} filter/search elements:")
        for i, elem in enumerate(filter_elements[:10]):
            try:
                tag = elem.tag_name
                elem_id = elem.get_attribute("id")
                elem_class = elem.get_attribute("class")
                elem_text = elem.text[:50] if elem.text else ""

                print(f"  Element {i+1}:")
                print(f"    Tag: {tag}")
                print(f"    ID: {elem_id}")
                print(f"    Class: {elem_class}")
                print(f"    Text: {elem_text}")
            except:
                pass

        # Try common filter patterns
        print("\n" + "-" * 70)
        print("TRYING COMMON PATTERNS FOR TEAM INPUT")
        print("-" * 70)

        patterns = [
            (By.ID, "team"),
            (By.ID, "club"),
            (By.ID, "equipe"),
            (By.NAME, "team"),
            (By.NAME, "club"),
            (By.NAME, "equipe"),
            (By.CSS_SELECTOR, "input[placeholder*='quipe']"),
            (By.CSS_SELECTOR, "input[placeholder*='club']"),
            (By.CSS_SELECTOR, "input[placeholder*='team']"),
        ]

        for by, value in patterns:
            try:
                elements = driver.find_elements(by, value)
                if elements:
                    print(f"\n  FOUND: {by} = '{value}'")
                    for elem in elements:
                        print(f"    Element: {elem.tag_name}")
                        print(f"    ID: {elem.get_attribute('id')}")
                        print(f"    Name: {elem.get_attribute('name')}")
                        print(f"    Placeholder: {elem.get_attribute('placeholder')}")
                        print(f"    Class: {elem.get_attribute('class')}")
            except:
                pass

        print("\n" + "-" * 70)
        print("PAGE SOURCE SAMPLE (first 2000 chars of body)")
        print("-" * 70)
        try:
            body = driver.find_element(By.TAG_NAME, "body")
            print(body.get_attribute("innerHTML")[:2000])
        except:
            pass

        input("\nPress Enter to close browser and continue to match page diagnosis...")

    finally:
        driver.quit()


def diagnose_match_page():
    """Diagnose a specific match page structure"""
    match_url = "https://rolskanet.fr/sportif/live/125547"

    print("\n" + "=" * 70)
    print(f"DIAGNOSING MATCH PAGE: {match_url}")
    print("=" * 70)

    options = Options()
    driver = webdriver.Chrome(options=options)

    try:
        driver.get(match_url)
        print("\nWaiting for page to load...")
        time.sleep(5)

        print("\n" + "-" * 70)
        print("LOOKING FOR TABS")
        print("-" * 70)

        # Look for tab elements
        tabs = driver.find_elements(By.XPATH, "//*[contains(@class, 'tab') or contains(@role, 'tab')]")
        print(f"\nFound {len(tabs)} tab elements:")
        for i, tab in enumerate(tabs):
            try:
                tab_text = tab.text
                tab_class = tab.get_attribute("class")
                tab_href = tab.get_attribute("href")
                tab_role = tab.get_attribute("role")

                print(f"  Tab {i+1}:")
                print(f"    Text: {tab_text}")
                print(f"    Class: {tab_class}")
                print(f"    Href: {tab_href}")
                print(f"    Role: {tab_role}")
            except:
                pass

        # Look for "Composition" specifically
        print("\n" + "-" * 70)
        print("LOOKING FOR 'COMPOSITION' TAB")
        print("-" * 70)

        composition_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Composition') or contains(text(), 'composition')]")
        print(f"\nFound {len(composition_elements)} elements with 'Composition':")
        for i, elem in enumerate(composition_elements):
            try:
                print(f"  Element {i+1}:")
                print(f"    Tag: {elem.tag_name}")
                print(f"    Text: {elem.text}")
                print(f"    Class: {elem.get_attribute('class')}")
                print(f"    ID: {elem.get_attribute('id')}")

                # Try to click it
                if elem.tag_name in ['a', 'button']:
                    print(f"    -> This looks clickable! Clicking...")
                    elem.click()
                    time.sleep(2)
                    print(f"    -> Clicked!")
            except Exception as e:
                print(f"    Error: {e}")

        print("\n" + "-" * 70)
        print("LOOKING FOR PLAYER/JERSEY DATA")
        print("-" * 70)

        # Look for tables
        tables = driver.find_elements(By.TAG_NAME, "table")
        print(f"\nFound {len(tables)} tables:")
        for i, table in enumerate(tables):
            try:
                print(f"\n  Table {i+1}:")
                print(f"    Class: {table.get_attribute('class')}")

                # Get first few rows
                rows = table.find_elements(By.TAG_NAME, "tr")
                print(f"    Rows: {len(rows)}")

                for j, row in enumerate(rows[:5]):  # First 5 rows
                    cells = row.find_elements(By.TAG_NAME, "td")
                    if not cells:
                        cells = row.find_elements(By.TAG_NAME, "th")

                    cell_texts = [cell.text for cell in cells]
                    print(f"      Row {j+1}: {cell_texts}")
            except:
                pass

        # Look for team names
        print("\n" + "-" * 70)
        print("LOOKING FOR TEAM NAMES")
        print("-" * 70)

        paris_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'PARIS') or contains(text(), 'Paris')]")
        print(f"\nFound {len(paris_elements)} elements with 'PARIS':")
        for i, elem in enumerate(paris_elements[:10]):
            try:
                print(f"  Element {i+1}:")
                print(f"    Text: {elem.text[:100]}")
                print(f"    Tag: {elem.tag_name}")
                print(f"    Class: {elem.get_attribute('class')}")
            except:
                pass

        # Look for numbers (potential jersey numbers)
        print("\n" + "-" * 70)
        print("PAGE SOURCE SAMPLE FOR PLAYER DATA")
        print("-" * 70)

        # Try to find divs or sections with "player", "roster", "lineup", "composition"
        player_sections = driver.find_elements(By.XPATH, "//*[contains(@class, 'player') or contains(@class, 'roster') or contains(@class, 'lineup') or contains(@class, 'composition')]")
        print(f"\nFound {len(player_sections)} player/roster sections:")
        for i, section in enumerate(player_sections[:5]):
            try:
                print(f"\n  Section {i+1}:")
                print(f"    Tag: {section.tag_name}")
                print(f"    Class: {section.get_attribute('class')}")
                print(f"    HTML: {section.get_attribute('outerHTML')[:500]}")
            except:
                pass

        input("\nPress Enter to close browser...")

    finally:
        driver.quit()


if __name__ == "__main__":
    print("\n\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 15 + "ROLSKANET.FR SELECTOR DIAGNOSTICS" + " " * 20 + "║")
    print("╚" + "=" * 68 + "╝")
    print("\nThis script will open the website and analyze its structure.")
    print("It will help identify the correct HTML selectors for scraping.\n")

    try:
        # Step 1: Diagnose main page
        diagnose_main_page()

        # Step 2: Diagnose match page
        diagnose_match_page()

        print("\n" + "=" * 70)
        print("DIAGNOSIS COMPLETE!")
        print("=" * 70)
        print("\nReview the output above to identify:")
        print("  1. Filter input fields and button selectors")
        print("  2. Match result row selectors")
        print("  3. Composition tab selector")
        print("  4. Player roster table structure")
        print("  5. Jersey number and player name selectors")

    except Exception as e:
        print(f"\nError during diagnosis: {e}")
        import traceback
        traceback.print_exc()
