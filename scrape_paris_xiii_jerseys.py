#!/usr/bin/env python3
"""
Scraper for PARIS XIII roller hockey player jersey numbers
Navigates through league pages on rolskanet.fr and extracts jersey numbers
"""

import csv
import re
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.options import Options


class ParisXIIIScraper:
    def __init__(self, headless=False):
        """Initialize the scraper with Selenium WebDriver"""
        chrome_options = Options()
        if headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")

        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, 20)  # Increased timeout for dynamic content
        self.players_data = []
        self.main_window = None  # Track the main window handle

    def ensure_main_tab(self, extract_links_from_extra_tabs=False):
        """Ensure we're on the main tab and close any extra tabs

        Args:
            extract_links_from_extra_tabs: If True, extract match links from extra tabs before closing

        Returns:
            List of match links if extract_links_from_extra_tabs=True, else empty list
        """
        extracted_links = []

        try:
            # Get all window handles
            all_windows = self.driver.window_handles
            print(f"    [TAB CHECK] Total tabs: {len(all_windows)}")

            # If we haven't set main window yet, set it
            if self.main_window is None:
                self.main_window = all_windows[0]
                print(f"    [TAB] Set main window handle: {self.main_window[:8]}...")

            # If there are multiple windows, process extras
            if len(all_windows) > 1:
                print(f"    [TAB] Detected {len(all_windows)} tabs")

                for idx, window in enumerate(all_windows):
                    if window != self.main_window:
                        self.driver.switch_to.window(window)
                        current_url = self.driver.current_url
                        print(f"    [TAB {idx+1}] URL: {current_url}")

                        # If we should extract links from this tab
                        if extract_links_from_extra_tabs:
                            # Check if this tab has match results
                            if '/sportif/live/' not in current_url:  # Not already on a single match page
                                print(f"    [TAB {idx+1}] Extracting links from this tab...")
                                # Extract links from this tab
                                result_links = self.driver.find_elements(
                                    By.XPATH, "//a[contains(@href, '/sportif/live/')]"
                                )

                                for link in result_links:
                                    try:
                                        url = self.driver.execute_script("return arguments[0].href;", link)
                                        if url and '/sportif/live/' in url and '/rapport' not in url:
                                            text = self.driver.execute_script("return arguments[0].innerText;", link)
                                            match_info = text.strip() if text else f"Match {url.split('/')[-1]}"
                                            if url not in [m[0] for m in extracted_links]:
                                                extracted_links.append((url, match_info))
                                                print(f"    [TAB {idx+1}] Found match: {match_info[:50]}...")
                                    except:
                                        continue

                                print(f"    [TAB {idx+1}] Extracted {len(extracted_links)} match links")

                        print(f"    [TAB CLOSE] Closing tab {idx+1}")
                        self.driver.close()

                # Switch back to main window
                print(f"    [TAB SWITCH] Switching back to main window")
                self.driver.switch_to.window(self.main_window)
                main_url = self.driver.current_url
                print(f"    [TAB] Back on main tab, URL: {main_url}")
                time.sleep(1)

            # Make sure we're on the main window
            if self.driver.current_window_handle != self.main_window:
                print(f"    [TAB SWITCH] Switching to main window from wrong tab")
                self.driver.switch_to.window(self.main_window)

        except Exception as e:
            print(f"    [TAB ERROR] Error managing tabs: {e}")
            import traceback
            traceback.print_exc()

        return extracted_links

    def scrape_specific_categories(self, base_url="https://rolskanet.fr/sportif/synthese/rencontres/LH",
                                   league_name=None, categories=None):
        """Scrape only specific categories from a league"""
        if not categories:
            return

        print(f"Navigating to: {base_url}")
        self.driver.get(base_url)
        print("Waiting for page to fully load...")
        time.sleep(8)

        # Set the main window handle
        self.main_window = self.driver.current_window_handle

        # Select the league
        print(f"\nSelecting league: {league_name}")
        self.select_league(league_name)

        all_match_links = []

        # Loop through specified categories only
        for cat_idx, category in enumerate(categories, 1):
            print(f"\n{'='*60}")
            print(f"[Category {cat_idx}/{len(categories)}] {category}")
            print(f"{'='*60}")

            try:
                # Reload page to reset filters
                if cat_idx > 1:
                    print("  Reloading page to reset filters...")
                    self.driver.get(base_url)
                    time.sleep(5)
                    self.select_league(league_name)

                # Select category
                self.select_category(category)

                # Get all filter options for Poule, Journée, and Phase
                poules = self.get_filter_options("Poule")
                journees = self.get_filter_options("Journée")
                phases = self.get_filter_options("Phase")

                # Determine what to iterate
                if not poules and not journees and not phases:
                    # No sub-filters, just filter directly
                    print("  No sub-filters found, filtering directly...")
                    self.filter_team("PARIS XIII")
                    match_links = self.get_match_links()

                    if match_links:
                        print(f"  Found {len(match_links)} PARIS XIII matches")
                        all_match_links.extend(match_links)
                else:
                    # Iterate through all combinations
                    self._iterate_filters(base_url, league_name, category, poules, journees, phases, all_match_links)

            except Exception as e:
                print(f"  Error processing category {category}: {e}")
                import traceback
                traceback.print_exc()
                continue

        # Remove duplicates
        unique_matches = {}
        for url, info in all_match_links:
            if url not in unique_matches:
                unique_matches[url] = info

        print(f"\n{'='*60}")
        print(f"LEAGUE TOTAL: Found {len(unique_matches)} unique PARIS XIII matches")
        print(f"{'='*60}")

        # Scrape each match
        for idx, (match_url, match_info) in enumerate(unique_matches.items(), 1):
            print(f"\n[{idx}/{len(unique_matches)}] Scraping: {match_info}")
            self.scrape_match_details(match_url, match_info)
            time.sleep(2)

    def scrape_all_matches(self, base_url="https://rolskanet.fr/sportif/synthese/rencontres/LH",
                          league_name="11 - LIGUE REGIONALE ILE DE FRANCE"):
        """Main scraping method: filter for PARIS XIII and scrape all matches"""
        print(f"Navigating to: {base_url}")
        self.driver.get(base_url)
        print("Waiting for page to fully load...")
        time.sleep(8)  # Wait for JavaScript to load (increased for dynamic IDs)

        # Set the main window handle
        self.main_window = self.driver.current_window_handle

        # Step 1: Select the league
        print(f"\nSelecting league: {league_name}")
        self.select_league(league_name)

        # Step 2: Get all available categories
        print("\nGetting all available categories...")
        categories = self.get_categories()
        print(f"Found {len(categories)} categories to check")

        all_match_links = []

        # Step 3: Loop through each category
        for cat_idx, category in enumerate(categories, 1):
            print(f"\n{'='*60}")
            print(f"[Category {cat_idx}/{len(categories)}] {category}")
            print(f"{'='*60}")

            try:
                # Reload page to reset filters
                if cat_idx > 1:
                    print("  Reloading page to reset filters...")
                    self.driver.get(base_url)
                    time.sleep(5)
                    self.select_league(league_name)

                # Select category
                self.select_category(category)

                # Get all filter options for Poule, Journée, and Phase
                poules = self.get_filter_options("Poule")
                journees = self.get_filter_options("Journée")
                phases = self.get_filter_options("Phase")

                # Determine what to iterate
                if not poules and not journees and not phases:
                    # No sub-filters, just filter directly
                    print("  No sub-filters found, filtering directly...")
                    self.filter_team("PARIS XIII")
                    match_links = self.get_match_links()

                    if match_links:
                        print(f"  Found {len(match_links)} PARIS XIII matches")
                        all_match_links.extend(match_links)
                else:
                    # Iterate through all combinations
                    self._iterate_filters(base_url, league_name, category, poules, journees, phases, all_match_links)

            except Exception as e:
                print(f"  Error processing category {category}: {e}")
                import traceback
                traceback.print_exc()
                continue

        # Remove duplicates
        unique_matches = {}
        for url, info in all_match_links:
            if url not in unique_matches:
                unique_matches[url] = info

        print(f"\n{'='*60}")
        print(f"LEAGUE TOTAL: Found {len(unique_matches)} unique PARIS XIII matches")
        print(f"{'='*60}")

        # Scrape each match
        for idx, (match_url, match_info) in enumerate(unique_matches.items(), 1):
            print(f"\n[{idx}/{len(unique_matches)}] Scraping: {match_info}")
            self.scrape_match_details(match_url, match_info)
            time.sleep(2)  # Be polite to the server

    def select_league(self, league_name):
        """Select a league from the second multiselect dropdown (first is season)"""
        try:
            # Wait for multiselects to be present
            # Index 0 = Season, Index 1 = League, Index 2 = Category
            multiselects = self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "span.multiselect__single"))
            )

            if len(multiselects) < 2:
                raise Exception("Could not find league selector")

            league_selector = multiselects[1]  # Second one is league
            print(f"  Current league: {league_selector.text}")

            # Scroll into view and click to open dropdown
            self.driver.execute_script("arguments[0].scrollIntoView(true);", league_selector)
            time.sleep(0.5)
            league_selector.click()
            time.sleep(2)

            # Find the option with the league name
            # Try both .multiselect__element and .multiselect__option
            options = self.driver.find_elements(By.CSS_SELECTOR, ".multiselect__element .multiselect__option")

            if not options:
                options = self.driver.find_elements(By.CSS_SELECTOR, ".multiselect__element")

            print(f"  Found {len(options)} league options")

            for option in options:
                option_text = option.text.strip()
                if league_name in option_text:
                    print(f"  Selecting: {option_text}")
                    option.click()
                    time.sleep(3)  # Wait for page to update after selection
                    return

            # If exact match not found, try partial match
            for option in options:
                option_text = option.text.strip()
                # Try matching just the number (e.g., "11" in "11 - LIGUE REGIONALE ILE DE FRANCE")
                league_parts = league_name.split(" - ")
                if league_parts and league_parts[0] in option_text:
                    print(f"  Selecting (partial match): {option_text}")
                    option.click()
                    time.sleep(3)
                    return

            raise Exception(f"Could not find league: {league_name}")

        except Exception as e:
            print(f"  Error selecting league: {e}")
            raise

    def get_categories(self):
        """Get all available categories from the third multiselect dropdown"""
        categories = []

        try:
            # Wait for page to settle after league selection
            time.sleep(2)

            # Re-find the third span.multiselect__single (category selector)
            # Index 0 = Season, Index 1 = League, Index 2 = Category
            # Need to refetch because DOM was updated after league selection
            multiselects = self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "span.multiselect__single"))
            )

            if len(multiselects) < 3:
                print("  Warning: Could not find category selector, might not be available for this league")
                return []

            category_selector = multiselects[2]  # Third one is category
            print(f"  Category selector found: {category_selector.text}")

            # Click to open dropdown
            self.driver.execute_script("arguments[0].scrollIntoView(true);", category_selector)
            time.sleep(0.5)
            category_selector.click()
            time.sleep(2)

            # Get all options
            options = self.driver.find_elements(By.CSS_SELECTOR, ".multiselect__element .multiselect__option")

            if not options:
                options = self.driver.find_elements(By.CSS_SELECTOR, ".multiselect__element")

            print(f"  Found {len(options)} category options")

            for option in options:
                category_text = option.text.strip()
                if category_text and category_text not in categories:
                    categories.append(category_text)
                    print(f"    - {category_text}")

            # Close dropdown by clicking elsewhere or pressing escape
            # Re-fetch to avoid stale element
            multiselects = self.driver.find_elements(By.CSS_SELECTOR, "span.multiselect__single")
            if len(multiselects) >= 3:
                multiselects[2].click()
            time.sleep(1)

            return categories

        except Exception as e:
            print(f"  Error getting categories: {e}")
            import traceback
            traceback.print_exc()
            return []

    def get_filter_options(self, filter_type):
        """Get all available options for a specific filter type (Poule, Journée, or Phase)"""
        options_list = []

        try:
            # Wait for page to settle
            time.sleep(1)

            # Find all multiselect containers
            all_multiselects = self.driver.find_elements(By.CSS_SELECTOR, "div.multiselect")

            target_container = None

            for container in all_multiselects:
                try:
                    inputs = container.find_elements(By.CSS_SELECTOR, "input.multiselect__input")

                    if not inputs:
                        continue

                    for inp in inputs:
                        placeholder = inp.get_attribute("placeholder")

                        if not placeholder:
                            continue

                        # Match exact filter type
                        if filter_type.lower() in placeholder.lower():
                            if container.is_displayed():
                                target_container = container
                                print(f"    {filter_type} selector found (placeholder: {placeholder})")
                                break

                    if target_container:
                        break

                except:
                    continue

            if not target_container:
                return []

            # Click to open dropdown
            target_container.click()
            time.sleep(2)

            # Get all options
            options = self.driver.find_elements(By.CSS_SELECTOR, ".multiselect__element .multiselect__option")

            if not options:
                options = self.driver.find_elements(By.CSS_SELECTOR, ".multiselect__element")

            print(f"    Found {len(options)} {filter_type} options")

            for option in options:
                option_text = option.text.strip()
                if option_text and option_text not in options_list:
                    options_list.append(option_text)
                    print(f"      - {option_text}")

            # Close dropdown
            target_container.click()
            time.sleep(1)

            return options_list

        except Exception as e:
            print(f"    Error getting {filter_type} options: {e}")
            return []

    def _iterate_filters(self, base_url, league_name, category, poules, journees, phases, all_match_links):
        """Iterate through all combinations of Poule, Journée, and Phase filters"""
        # If no poules, use empty list to trigger at least one iteration
        poules = poules if poules else [None]
        journees = journees if journees else [None]
        phases = phases if phases else [None]

        total_combinations = len(poules) * len(journees) * len(phases)
        combo_idx = 0

        for poule in poules:
            for journee in journees:
                for phase in phases:
                    combo_idx += 1

                    # Build filter description
                    filters = []
                    if poule:
                        filters.append(f"Poule: {poule}")
                    if journee:
                        filters.append(f"Journée: {journee}")
                    if phase:
                        filters.append(f"Phase: {phase}")

                    filter_desc = " | ".join(filters) if filters else "No filters"

                    print(f"\n  --- Combination {combo_idx}/{total_combinations}: {filter_desc} ---")

                    try:
                        # Reload page if not the first combination
                        if combo_idx > 1:
                            print("    Reloading page...")
                            # First ensure we're on the main tab (no need to extract links before reload)
                            self.ensure_main_tab(extract_links_from_extra_tabs=False)
                            self.driver.get(base_url)
                            time.sleep(5)
                            # Set main window after reload
                            self.main_window = self.driver.current_window_handle
                            self.select_league(league_name)
                            self.select_category(category)

                        # Select filters in order
                        if poule:
                            print(f"    Selecting Poule: {poule}")
                            self.select_filter_option("Poule", poule)

                        if journee:
                            print(f"    Selecting Journée: {journee}")
                            self.select_filter_option("Journée", journee)

                        if phase:
                            print(f"    Selecting Phase: {phase}")
                            self.select_filter_option("Phase", phase)

                        # Close any tabs that might have opened during filter selection
                        print(f"    [CHECK] Ensuring only main tab before filtering...")
                        self.ensure_main_tab(extract_links_from_extra_tabs=False)

                        # Filter for PARIS XIII (returns links from extra tabs if found)
                        extra_tab_links = self.filter_team("PARIS XIII")

                        # Verify we're on the filter page before getting links
                        current_url = self.driver.current_url
                        if '/sportif/live/' in current_url:
                            print(f"    WARNING: On match page after filtering: {current_url}")
                            print(f"    Going back to filter page...")
                            self.driver.back()
                            time.sleep(3)

                        # Get match links from current tab
                        match_links = self.get_match_links()

                        # Combine with links from extra tabs
                        if extra_tab_links:
                            print(f"    [COMBINE] Adding {len(extra_tab_links)} links from extra tabs")
                            match_links.extend(extra_tab_links)

                        if match_links:
                            print(f"    ✓ Found {len(match_links)} PARIS XIII matches")
                            all_match_links.extend(match_links)
                        else:
                            print(f"    No PARIS XIII matches")

                        # IMPORTANT: Close any extra tabs and return to main tab (no need to extract, already done)
                        self.ensure_main_tab(extract_links_from_extra_tabs=False)

                        # IMPORTANT: Verify we're still on the filter page after getting links
                        # Sometimes the page might navigate away accidentally
                        current_url = self.driver.current_url
                        if '/sportif/live/' in current_url:
                            print(f"    WARNING: Accidentally navigated to match page, going back...")
                            self.driver.back()
                            time.sleep(2)

                    except Exception as e:
                        print(f"    Error: {e}")
                        # Check if we accidentally navigated away
                        try:
                            current_url = self.driver.current_url
                            if '/sportif/live/' in current_url:
                                print(f"    Navigating back to filter page...")
                                self.driver.back()
                                time.sleep(2)
                        except:
                            pass
                        continue

    def select_filter_option(self, filter_type, option_name):
        """Select an option from a specific filter (Poule, Journée, or Phase)"""
        try:
            # Wait a bit for any previous operations to settle
            time.sleep(1)

            # Find the container for this filter type
            all_multiselects = self.driver.find_elements(By.CSS_SELECTOR, "div.multiselect")

            target_container = None

            for container in all_multiselects:
                try:
                    inputs = container.find_elements(By.CSS_SELECTOR, "input.multiselect__input")

                    if not inputs:
                        continue

                    for inp in inputs:
                        placeholder = inp.get_attribute("placeholder")

                        if not placeholder:
                            continue

                        if filter_type.lower() in placeholder.lower():
                            if container.is_displayed():
                                target_container = container
                                break

                    if target_container:
                        break

                except:
                    continue

            if not target_container:
                raise Exception(f"Could not find {filter_type} selector")

            # Click to open dropdown
            target_container.click()
            time.sleep(2)

            # Find the option with the name
            options = self.driver.find_elements(By.CSS_SELECTOR, ".multiselect__element .multiselect__option")

            if not options:
                options = self.driver.find_elements(By.CSS_SELECTOR, ".multiselect__element")

            for option in options:
                if option_name in option.text:
                    print(f"      [CLICK] Clicking {filter_type} option: {option.text}")

                    # Check tabs before click
                    tabs_before = len(self.driver.window_handles)

                    option.click()

                    # Check tabs after click
                    tabs_after = len(self.driver.window_handles)
                    if tabs_after > tabs_before:
                        print(f"      [EVENT] Option click opened {tabs_after - tabs_before} new tab(s)!")

                    time.sleep(2)
                    return

            raise Exception(f"Could not find {filter_type} option: {option_name}")

        except Exception as e:
            print(f"      Error selecting {filter_type}: {e}")
            raise

    def select_category(self, category_name):
        """Select a category from the third multiselect dropdown"""
        try:
            # Wait a bit for any previous operations to settle
            time.sleep(1)

            # Re-find the third span.multiselect__single (category selector)
            # Index 0 = Season, Index 1 = League, Index 2 = Category
            multiselects = self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "span.multiselect__single"))
            )

            if len(multiselects) < 3:
                raise Exception("Could not find category selector")

            category_selector = multiselects[2]  # Third one is category

            # Scroll into view and click to open dropdown
            self.driver.execute_script("arguments[0].scrollIntoView(true);", category_selector)
            time.sleep(0.5)
            category_selector.click()
            time.sleep(2)

            # Find the option with the category name
            options = self.driver.find_elements(By.CSS_SELECTOR, ".multiselect__element .multiselect__option")

            if not options:
                options = self.driver.find_elements(By.CSS_SELECTOR, ".multiselect__element")

            for option in options:
                if category_name in option.text:
                    print(f"  Selecting category: {option.text}")
                    option.click()
                    time.sleep(3)
                    return

            raise Exception(f"Could not find category: {category_name}")

        except Exception as e:
            print(f"  Error selecting category: {e}")
            raise

    def filter_team(self, team_name):
        """Use the filter form to search for a specific team"""
        try:
            # First, clear the date range filter to get ALL matches (past and future)
            try:
                date_input = self.driver.find_element(By.ID, "daterange")
                print("  Clearing date range filter...")
                date_input.clear()

                # Close the date picker if it opened by clicking elsewhere
                # Click on a safe area like the page header
                try:
                    self.driver.find_element(By.TAG_NAME, "body").click()
                except:
                    pass

                time.sleep(1)
            except:
                print("  Date range filter not found or already clear")

            # Check if clearing date range opened any tabs
            tabs_after_date = len(self.driver.window_handles)
            print(f"  [CHECK] After clearing date - Tabs: {tabs_after_date}")
            if tabs_after_date > 1:
                print(f"  [WARNING] Date range clear opened {tabs_after_date - 1} tab(s)!")
                self.ensure_main_tab(extract_links_from_extra_tabs=False)

            # Find the team input field by placeholder (IDs are randomly generated)
            # Placeholder: "Filtrer par nom d'équipe ou n˚ de club"
            team_input = self.wait.until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "input[placeholder*='quipe']")
                )
            )

            print(f"  Entering '{team_name}' in team filter...")
            team_input.clear()
            team_input.send_keys(team_name)
            time.sleep(2)

            # CRITICAL: Check if entering team name opened any tabs
            print("  [CHECK] Checking for tabs after entering team name...")
            tabs_after_input = len(self.driver.window_handles)
            if tabs_after_input > 1:
                print(f"  [WARNING] {tabs_after_input - 1} extra tab(s) opened when entering team name!")
                # Close extra tabs and extract links
                self.ensure_main_tab(extract_links_from_extra_tabs=False)

            # Find and click the filter button - try multiple approaches
            print("  Looking for filter button...")
            filter_button = None

            # Try approach 1: Find all buttons and look for "Filtrer" text
            all_buttons = self.driver.find_elements(By.TAG_NAME, "button")

            for btn in all_buttons:
                try:
                    btn_text = btn.text.strip()
                    btn_type = btn.get_attribute("type")
                    if btn_text == "Filtrer" and btn_type == "submit":
                        filter_button = btn
                        print(f"  Found filter button!")
                        break
                except:
                    continue

            # Try approach 2: If not found, try CSS selector
            if not filter_button:
                try:
                    filter_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                    print("  Found filter button by CSS selector")
                except:
                    pass

            if not filter_button:
                raise Exception("Could not find filter button with any method")

            # Scroll to button to ensure it's visible
            self.driver.execute_script("arguments[0].scrollIntoView(true);", filter_button)
            time.sleep(1)

            print("  [CLICK] Clicking filter button...")

            # Store current URL and tab count before clicking
            url_before = self.driver.current_url
            tabs_before = len(self.driver.window_handles)
            print(f"  [STATE] Before click - URL: {url_before}, Tabs: {tabs_before}")

            filter_button.click()
            print(f"  [CLICK] Filter button clicked!")

            time.sleep(3)  # Reduced wait to check state sooner

            # Check tabs immediately after click
            tabs_after = len(self.driver.window_handles)
            print(f"  [STATE] After click - Tabs: {tabs_after}")

            if tabs_after > tabs_before:
                print(f"  [EVENT] Filter button opened {tabs_after - tabs_before} new tab(s)!")

            time.sleep(3)  # Continue waiting for results

            # Verify we didn't navigate away from the filter page
            url_after = self.driver.current_url
            print(f"  [STATE] After click - URL: {url_after}")

            if url_before != url_after:
                print(f"  [EVENT] URL changed from {url_before} to {url_after}")

                if '/sportif/live/' in url_after:
                    print("  [WARNING] Filter button caused navigation to match page, going back...")
                    self.driver.back()
                    time.sleep(3)
                    # Try clicking filter button again
                    filter_button = None
                    all_buttons = self.driver.find_elements(By.TAG_NAME, "button")
                    for btn in all_buttons:
                        try:
                            if btn.text.strip() == "Filtrer" and btn.get_attribute("type") == "submit":
                                filter_button = btn
                                break
                        except:
                            continue

                    if filter_button:
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", filter_button)
                        time.sleep(1)
                        print(f"  [CLICK] Re-clicking filter button...")
                        filter_button.click()
                        time.sleep(6)

            # Extract links from any extra tabs before closing them (the results might be there!)
            extra_tab_links = self.ensure_main_tab(extract_links_from_extra_tabs=True)

            if extra_tab_links:
                print(f"  [SUCCESS] Extracted {len(extra_tab_links)} links from extra tabs!")

            # Check if we're still on filter page
            final_url = self.driver.current_url
            print(f"  [STATE] Final URL: {final_url}")

            if '/sportif/live/' in final_url:
                print(f"  [ERROR] After filtering, ended up on match page: {final_url}")
                print(f"  Going back to filter page...")
                self.driver.back()
                time.sleep(3)
            else:
                print("  [SUCCESS] Filter applied successfully!")

            # Return the links extracted from extra tabs (if any)
            return extra_tab_links

        except Exception as e:
            print(f"Error applying filter: {e}")
            import traceback
            traceback.print_exc()
            raise

    def get_match_links(self):
        """Extract all match links from the filtered results (without clicking)"""
        match_links = []

        try:
            print(f"    [LINKS] Starting to extract match links...")

            # Wait a moment for results to load
            time.sleep(2)

            # Store current URL to verify we don't navigate away
            starting_url = self.driver.current_url
            print(f"    [LINKS] Current URL: {starting_url}")

            # Check if we're already on a match page (auto-redirect with single result)
            if '/sportif/live/' in starting_url:
                print(f"    [LINKS] Auto-redirected to match page (single result): {starting_url}")
                # Extract this match URL and go back
                match_id = starting_url.split('/sportif/live/')[-1].split('/')[0]
                match_links.append((starting_url.split('#')[0], f"Match {match_id}"))
                print(f"    [LINKS] Going back to filter page...")
                self.driver.back()
                time.sleep(2)
                return match_links

            # Look for all links that go to match pages
            # Pattern: /sportif/live/{match_id}
            result_links = self.driver.find_elements(
                By.XPATH, "//a[contains(@href, '/sportif/live/')]"
            )

            print(f"    [LINKS] Found {len(result_links)} potential match links")

            # Debug: Print page title and some content
            page_title = self.driver.title
            print(f"    [LINKS] Page title: {page_title}")

            # Check if there's any content indicating results
            try:
                body_text = self.driver.find_element(By.TAG_NAME, "body").text[:200]
                print(f"    [LINKS] Body text sample: {body_text[:100]}...")
            except:
                pass

            for link in result_links:
                try:
                    # Get URL using JavaScript to avoid any interaction
                    url = self.driver.execute_script("return arguments[0].href;", link)

                    # Skip if not a valid match link
                    if not url or '/sportif/live/' not in url:
                        continue

                    # Skip if it's a rapport/PDF link
                    if '/rapport' in url:
                        continue

                    # Get match description using JavaScript to avoid triggering events
                    text = self.driver.execute_script("return arguments[0].innerText;", link)

                    # If text is empty, try to get context from parent
                    if not text or not text.strip():
                        try:
                            parent = link.find_element(By.XPATH, "./..")
                            text = self.driver.execute_script("return arguments[0].innerText;", parent)
                            text = text.strip()[:200]  # Limit length
                        except:
                            pass

                    match_info = text.strip() if text else f"Match {url.split('/')[-1]}"

                    # Avoid duplicates
                    if url not in [m[0] for m in match_links]:
                        match_links.append((url, match_info))

                except Exception as e:
                    # Skip this link and continue
                    continue

            # Verify we're still on the same page
            current_url = self.driver.current_url
            if current_url != starting_url:
                print(f"    WARNING: Page changed during link extraction!")
                print(f"    Before: {starting_url}")
                print(f"    After: {current_url}")

        except Exception as e:
            print(f"    Error extracting match links: {e}")

        return match_links

    def scrape_match_details(self, match_url, match_info):
        """Extract player jersey numbers from a specific match"""
        print(f"  Opening match page...")

        try:
            # Navigate to match page
            self.driver.get(match_url)
            time.sleep(3)

            # Verify we're on a match detail page
            if '/sportif/live/' not in self.driver.current_url:
                print(f"  Warning: Not on a match page (URL: {self.driver.current_url})")
                return

            # Click on Composition tab
            print("  Clicking Composition tab...")
            try:
                composition_tab = self.wait.until(
                    EC.element_to_be_clickable((By.ID, "effectif-tab"))
                )
                composition_tab.click()
                time.sleep(3)  # Wait for tab content to load
            except TimeoutException:
                print("  Warning: Could not find Composition tab")
                return

            # Find PARIS XIII team section
            print("  Looking for PARIS XIII roster...")

            try:
                # Find the column containing PARIS XIII
                # Look for h5 with text containing "PARIS XIII"
                paris_header = self.driver.find_element(
                    By.XPATH,
                    "//h5[contains(text(), 'PARIS XIII') or contains(text(), 'PARIS 13')]"
                )

                # Get the parent column (col-12 col-md-6 col-lg-4)
                paris_column = paris_header.find_element(
                    By.XPATH,
                    "./ancestor::div[contains(@class, 'col-')]"
                )

                print("  Found PARIS XIII team section!")

                # Find all player cards in this column
                player_cards = paris_column.find_elements(
                    By.CSS_SELECTOR, ".card.card-body.p-2.mb-1"
                )

                print(f"  Found {len(player_cards)} players in roster")

                for card in player_cards:
                    try:
                        # Get the <strong> element containing jersey and name
                        strong_elem = card.find_element(By.TAG_NAME, "strong")
                        strong_text = strong_elem.text.strip()

                        # Extract jersey number from badge
                        # Badge contains "N˚XX " format
                        badge = card.find_element(By.CSS_SELECTOR, ".badge.badge-light")
                        badge_text = badge.text.strip()

                        # Parse jersey number from "N˚XX " format
                        jersey_match = re.search(r'N[˚°]\s*(\d+)', badge_text)
                        if jersey_match:
                            jersey_num = jersey_match.group(1)
                        else:
                            continue

                        # Get player name (it's in strong_text after the badge)
                        # Remove the badge text to get just the name
                        player_name = strong_text.replace(badge_text, '').strip()

                        if jersey_num and player_name:
                            # Check if already in data (avoid duplicates)
                            existing = next(
                                (p for p in self.players_data
                                 if p['player_name'] == player_name and p['jersey_number'] == jersey_num),
                                None
                            )

                            if not existing:
                                player_data = {
                                    'player_name': player_name,
                                    'jersey_number': jersey_num,
                                    'league': match_info,
                                    'match_url': match_url
                                }
                                self.players_data.append(player_data)
                                print(f"    ✓ {player_name} - N˚{jersey_num}")

                    except Exception as e:
                        # Skip cards that don't match expected structure
                        continue

            except NoSuchElementException:
                print("  Warning: Could not find PARIS XIII team section in this match")
                return

        except Exception as e:
            print(f"  Error scraping match: {e}")
            import traceback
            traceback.print_exc()

    def export_to_csv(self, filename=None):
        """Export collected data to CSV"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"paris_xiii_jerseys_{timestamp}.csv"

        if not self.players_data:
            print("\nNo data to export!")
            return

        print(f"\nExporting {len(self.players_data)} player records to {filename}")

        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['player_name', 'jersey_number', 'league', 'match_url']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()
            for player in self.players_data:
                writer.writerow(player)

        print(f"Successfully exported to {filename}")

        # Print summary
        unique_players = {}
        for p in self.players_data:
            key = (p['player_name'], p['jersey_number'])
            if key not in unique_players:
                unique_players[key] = []
            unique_players[key].append(p['league'])

        unique_jerseys = set(p['jersey_number'] for p in self.players_data)

        print(f"\n{'='*60}")
        print("SUMMARY")
        print(f"{'='*60}")
        print(f"  Total records: {len(self.players_data)}")
        print(f"  Unique players: {len(unique_players)}")
        print(f"  Unique jersey numbers: {len(unique_jerseys)}")
        print(f"  Jersey numbers used: {', '.join(sorted(unique_jerseys, key=int))}")
        print(f"\n{'='*60}")
        print("PLAYERS AND JERSEYS")
        print(f"{'='*60}")

        for (name, jersey), leagues in sorted(unique_players.items(), key=lambda x: int(x[0][1])):
            print(f"  N˚{jersey:>3} - {name} (seen in {len(leagues)} match(es))")

    def close(self):
        """Close the browser"""
        self.driver.quit()


def main():
    """Main execution function"""
    print("=" * 60)
    print("PARIS XIII Jersey Number Scraper")
    print("=" * 60)

    scraper = ParisXIIIScraper(headless=False)

    # Define leagues and their categories to scrape
    leagues_to_scrape = [
        {
            "name": "11 - LIGUE REGIONALE ILE DE FRANCE",
            "categories": "all"  # Scrape all categories
        },
        {
            "name": "FFRS - FEDERATION FRANCAISE DE ROLLER ET SKATEBOARD",
            "categories": ["Nationale 1", "Nationale 2", "Nationale 3"]  # Only specific categories
        }
    ]

    try:
        for league_config in leagues_to_scrape:
            print(f"\n{'#'*60}")
            print(f"# LEAGUE: {league_config['name']}")
            print(f"{'#'*60}")

            if league_config['categories'] == "all":
                # Scrape all categories
                scraper.scrape_all_matches(league_name=league_config['name'])
            else:
                # Scrape only specific categories
                scraper.scrape_specific_categories(
                    league_name=league_config['name'],
                    categories=league_config['categories']
                )

        # Export results
        scraper.export_to_csv()

    except KeyboardInterrupt:
        print("\n\nScraping interrupted by user")
        if scraper.players_data:
            scraper.export_to_csv()

    except Exception as e:
        print(f"\nError during scraping: {e}")
        import traceback
        traceback.print_exc()

    finally:
        print("\nClosing browser...")
        scraper.close()


if __name__ == "__main__":
    main()
