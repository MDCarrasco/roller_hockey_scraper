#!/usr/bin/env python3
"""
Enhanced diagnostic to analyze the Composition tab content
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options


def diagnose_composition_tab():
    """Deep dive into Composition tab structure"""
    match_url = "https://rolskanet.fr/sportif/live/125547"

    print("=" * 70)
    print(f"DEEP DIVE: COMPOSITION TAB")
    print("=" * 70)

    options = Options()
    driver = webdriver.Chrome(options=options)

    try:
        driver.get(match_url)
        print("\nWaiting for page to load...")
        time.sleep(5)

        # Click Composition tab
        print("\nClicking Composition tab...")
        composition_tab = driver.find_element(By.ID, "effectif-tab")
        composition_tab.click()
        print("Clicked! Waiting for content to load...")
        time.sleep(3)

        # Get the active tab pane
        print("\n" + "-" * 70)
        print("ACTIVE TAB CONTENT")
        print("-" * 70)

        active_panes = driver.find_elements(By.CSS_SELECTOR, ".tab-pane.active")
        print(f"\nFound {len(active_panes)} active tab panes")

        for i, pane in enumerate(active_panes):
            print(f"\nActive Pane {i+1}:")
            print(f"  ID: {pane.get_attribute('id')}")
            print(f"  Class: {pane.get_attribute('class')}")
            print(f"\n  HTML Content (first 3000 chars):")
            print(pane.get_attribute('innerHTML')[:3000])

        # Look for any div/section with player data
        print("\n" + "-" * 70)
        print("SEARCHING FOR PLAYER DATA PATTERNS")
        print("-" * 70)

        # Pattern 1: Look for jersey number format "N˚XX"
        jersey_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'N˚')]")
        print(f"\nFound {len(jersey_elements)} elements with 'N˚':")
        for i, elem in enumerate(jersey_elements[:20]):
            try:
                print(f"  {i+1}. {elem.text[:100]}")
            except:
                pass

        # Pattern 2: Look for all divs in active tab
        print("\n" + "-" * 70)
        print("ALL DIVS IN COMPOSITION TAB")
        print("-" * 70)

        composition_divs = driver.find_elements(By.CSS_SELECTOR, "#effectif div")
        print(f"\nFound {len(composition_divs)} divs in #effectif:")
        for i, div in enumerate(composition_divs[:15]):
            try:
                div_class = div.get_attribute('class')
                div_text = div.text[:100] if div.text else ""
                if div_text:
                    print(f"  Div {i+1}:")
                    print(f"    Class: {div_class}")
                    print(f"    Text: {div_text}")
            except:
                pass

        # Pattern 3: Look for card/row structures
        print("\n" + "-" * 70)
        print("CARD/ROW STRUCTURES")
        print("-" * 70)

        cards = driver.find_elements(By.CSS_SELECTOR, "#effectif .card, #effectif .row, #effectif .list-group-item")
        print(f"\nFound {len(cards)} card/row elements:")
        for i, card in enumerate(cards[:10]):
            try:
                print(f"\n  Element {i+1}:")
                print(f"    Tag: {card.tag_name}")
                print(f"    Class: {card.get_attribute('class')}")
                print(f"    Text preview: {card.text[:200]}")
            except:
                pass

        # Pattern 4: Check if there's a specific team section
        print("\n" + "-" * 70)
        print("LOOKING FOR TEAM SECTIONS")
        print("-" * 70)

        # Look for elements containing "PARIS XIII"
        paris_sections = driver.find_elements(By.XPATH, "//*[@id='effectif']//*[contains(text(), 'PARIS')]")
        print(f"\nFound {len(paris_sections)} PARIS mentions in #effectif:")
        for i, section in enumerate(paris_sections[:5]):
            try:
                print(f"\n  Section {i+1}:")
                print(f"    Tag: {section.tag_name}")
                print(f"    Class: {section.get_attribute('class')}")
                print(f"    Text: {section.text[:100]}")

                # Try to find siblings or children with player data
                parent = section.find_element(By.XPATH, "./..")
                print(f"    Parent tag: {parent.tag_name}")
                print(f"    Parent class: {parent.get_attribute('class')}")

                # Look for player data near this element
                nearby_elements = parent.find_elements(By.XPATH, ".//*")
                print(f"    Child elements count: {len(nearby_elements)}")

                for j, child in enumerate(nearby_elements[:10]):
                    child_text = child.text[:100] if child.text else ""
                    if "N˚" in child_text or any(c.isdigit() for c in child_text[:3]):
                        print(f"      Child {j+1}: {child.tag_name} - {child_text}")
            except Exception as e:
                print(f"    Error: {e}")

        # Pattern 5: Full HTML dump of effectif tab
        print("\n" + "-" * 70)
        print("FULL HTML OF #effectif TAB (first 5000 chars)")
        print("-" * 70)

        try:
            effectif_tab = driver.find_element(By.ID, "effectif")
            print(effectif_tab.get_attribute('outerHTML')[:5000])
        except Exception as e:
            print(f"Error getting #effectif HTML: {e}")

        input("\n\nPress Enter to close browser...")

    finally:
        driver.quit()


if __name__ == "__main__":
    diagnose_composition_tab()
