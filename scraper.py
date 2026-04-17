from playwright.sync_api import sync_playwright, Page
import json
import re


class HapagScraperError(Exception):
    """Custom exception for scraper errors."""
    pass


class HapagInlandTariffScraper:
    def __init__(self, headless=False):
        self.headless = headless
        self.url = "https://www.hapag-lloyd.com/en/online-business/quotation/tariffs/inland-tariff.html"
        self.api_data = None

    def _setup_api_interception(self, page: Page):
        """Setup network interception to capture API responses."""
        def handle_response(response):
            # Look for tariff API endpoints
            if "tariff" in response.url.lower() or "inland" in response.url.lower():
                try:
                    if response.status == 200:
                        content_type = response.headers.get("content-type", "")
                        if "application/json" in content_type:
                            self.api_data = response.json()
                            print(f"[API] Captured response from: {response.url}")
                except Exception as e:
                    print(f"[API] Failed to parse response: {e}")

        page.on("response", handle_response)

    def _fill_date_field(self, page: Page, selector: str, date_value: str):
        """Fill date input field."""
        try:
            page.fill(selector, date_value)
        except Exception as e:
            print(f"[WARN] Failed to fill date field {selector}: {e}")

    def _select_dropdown(self, page: Page, label: str, value: str):
        """Handle both standard <select> and custom dropdowns."""
        try:
            # Try standard select first
            select_selector = f"select:near(:text('{label}'))"
            if page.locator(select_selector).count() > 0:
                page.select_option(select_selector, label=value)
                print(f"[INFO] Selected '{value}' from standard dropdown near '{label}'")
                return

            # Try custom dropdown (click + select)
            dropdown_trigger = page.locator(f"text={label}").locator("..").locator("button, div[role='button'], div.dropdown")
            if dropdown_trigger.count() > 0:
                dropdown_trigger.first.click()
                page.wait_for_timeout(500)
                page.locator(f"text={value}").first.click()
                print(f"[INFO] Selected '{value}' from custom dropdown near '{label}'")
                return

            print(f"[WARN] Could not find dropdown for '{label}'")
        except Exception as e:
            print(f"[WARN] Failed to select dropdown for '{label}': {e}")

    def _fill_text_input(self, page: Page, label: str, value: str):
        """Fill text input field by label."""
        try:
            # Try label-based selection
            input_selector = f"input:near(:text('{label}'))"
            if page.locator(input_selector).count() > 0:
                page.fill(input_selector, value)
                print(f"[INFO] Filled '{value}' in field near '{label}'")
                return

            # Try placeholder or name
            input_by_placeholder = page.locator(f"input[placeholder*='{label}' i]")
            if input_by_placeholder.count() > 0:
                input_by_placeholder.first.fill(value)
                print(f"[INFO] Filled '{value}' in field with placeholder '{label}'")
                return

            print(f"[WARN] Could not find input field for '{label}'")
        except Exception as e:
            print(f"[WARN] Failed to fill text input for '{label}': {e}")

    def fill_form(self, page: Page, inputs: dict):
        """Fill the inland tariff form with user inputs."""
        print("\n[STEP] Filling form...")

        # Fill base date
        date_selector = "input[type='date'], input[name*='date'], input[placeholder*='date' i]"
        if page.locator(date_selector).count() > 0:
            page.locator(date_selector).first.fill(inputs["base_date"])
            print(f"[INFO] Filled base date: {inputs['base_date']}")

        # Select carriage type (Precarriage/Oncarriage)
        carriage_label = "Precarriage" if inputs["carriage_type"] == "pre" else "Oncarriage"
        carriage_radio = page.locator(f"text={carriage_label}").locator("..")
        if carriage_radio.count() > 0:
            carriage_radio.first.click()
            print(f"[INFO] Selected {carriage_label}")

        # Fill inland section
        self._fill_text_input(page, "Country", inputs["inland_country"])
        self._fill_text_input(page, "Location", inputs["inland_location"])

        # Fill sea port section
        self._fill_text_input(page, "Port Country", inputs["sea_country"])
        self._fill_text_input(page, "Port", inputs["sea_location"])

        # Select container type
        container_selector = f"select:has-text('Container'), select[name*='container' i]"
        if page.locator(container_selector).count() > 0:
            try:
                page.select_option(container_selector, label=inputs["container_type"])
                print(f"[INFO] Selected container type: {inputs['container_type']}")
            except:
                print(f"[WARN] Failed to select container type")

        # Select mode of transport
        transport_selector = f"select:has-text('Transport'), select[name*='transport' i]"
        if page.locator(transport_selector).count() > 0:
            try:
                page.select_option(transport_selector, label=inputs["mode_of_transport"])
                print(f"[INFO] Selected mode of transport: {inputs['mode_of_transport']}")
            except:
                print(f"[WARN] Failed to select mode of transport")

    def submit_form(self, page: Page):
        """Submit the form and wait for results."""
        print("\n[STEP] Submitting form...")

        # Find and click submit button
        submit_selectors = [
            "button:has-text('Find')",
            "button:has-text('Search')",
            "button[type='submit']",
            "input[type='submit']"
        ]

        for selector in submit_selectors:
            if page.locator(selector).count() > 0:
                page.locator(selector).first.click()
                print("[INFO] Form submitted")
                break

        # Wait for results table
        try:
            page.wait_for_selector("table tbody tr", timeout=15000)
            print("[INFO] Results table loaded")
        except Exception as e:
            print(f"[WARN] Timeout waiting for results: {e}")

    def extract_table_data(self, page: Page) -> list:
        """Extract data from results table."""
        print("\n[STEP] Extracting table data...")

        # Check if API data was captured
        if self.api_data:
            print("[INFO] Using captured API data")
            return self._parse_api_data(self.api_data)

        # Fallback to DOM scraping
        results = []

        try:
            rows = page.locator("table tbody tr")
            row_count = rows.count()
            print(f"[INFO] Found {row_count} rows")

            for i in range(row_count):
                row = rows.nth(i)
                cells = row.locator("td")
                cell_count = cells.count()

                if cell_count >= 10:
                    result = {
                        "tariff": cells.nth(0).inner_text().strip(),
                        "from": cells.nth(1).inner_text().strip(),
                        "to": cells.nth(2).inner_text().strip(),
                        "type": cells.nth(3).inner_text().strip(),
                        "lower_weight": cells.nth(4).inner_text().strip(),
                        "upper_weight": cells.nth(5).inner_text().strip(),
                        "unit": cells.nth(6).inner_text().strip(),
                        "currency": cells.nth(7).inner_text().strip(),
                        "rate": cells.nth(8).inner_text().strip(),
                        "mode_of_transport": cells.nth(9).inner_text().strip(),
                        "effective_date": cells.nth(10).inner_text().strip() if cell_count > 10 else "",
                        "publishing_date": cells.nth(11).inner_text().strip() if cell_count > 11 else "",
                    }
                    results.append(result)

            print(f"[SUCCESS] Extracted {len(results)} records")
        except Exception as e:
            print(f"[ERROR] Failed to extract table data: {e}")
            return []

        return results

    def _parse_api_data(self, api_data: dict) -> list:
        """Parse API response data into structured format."""
        results = []
        # This is a fallback structure - adjust based on actual API response
        if isinstance(api_data, list):
            return api_data
        elif isinstance(api_data, dict):
            if "data" in api_data:
                return api_data["data"]
            elif "results" in api_data:
                return api_data["results"]
        return results

    def run(self, inputs: dict) -> list:
        """Main execution flow."""
        print("\n[START] Launching browser...")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            context = browser.new_context()
            page = context.new_page()

            # Setup API interception
            self._setup_api_interception(page)

            # Navigate to page
            print(f"[STEP] Navigating to {self.url}")
            page.goto(self.url, timeout=30000)

            # Wait for page to load
            page.wait_for_selector("text=Inland Tariff", timeout=10000)
            print("[INFO] Page loaded")

            # Fill form
            self.fill_form(page, inputs)

            # Submit and wait for results
            self.submit_form(page)

            # Extract data
            results = self.extract_table_data(page)

            # Keep browser open briefly to allow API capture
            page.wait_for_timeout(2000)

            browser.close()

            return results
