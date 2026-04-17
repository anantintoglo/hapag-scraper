#!/usr/bin/env python3
"""
Hapag-Lloyd Inland Tariff Scraper
Automates extraction of inland tariff data from Hapag-Lloyd website.
"""

import sys
from scraper import HapagInlandTariffScraper, HapagScraperError
from utils import get_user_input, save_to_json


def main():
    try:
        # Get user inputs from terminal
        inputs = get_user_input()

        # Initialize scraper (non-headless for debugging)
        scraper = HapagInlandTariffScraper(headless=False)

        # Run scraper
        results = scraper.run(inputs)

        # Save results
        if results:
            output_file = save_to_json(results, "output/result.json")
            print(f"\n[SUCCESS] Saved {len(results)} records to {output_file}")
            print(f"\nFirst record preview:")
            print(results[0] if results else "No data")
        else:
            print("\n[WARNING] No results found. Check form inputs and selectors.")
            # Save empty result anyway
            save_to_json([], "output/result.json")

        return 0

    except KeyboardInterrupt:
        print("\n\n[CANCELLED] User interrupted")
        return 1

    except HapagScraperError as e:
        print(f"\n[ERROR] Scraper error: {e}")
        return 1

    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
