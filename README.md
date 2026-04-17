# Hapag-Lloyd Inland Tariff Scraper

Production-ready Playwright automation for extracting inland tariff data from Hapag-Lloyd.

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers (first time only)
playwright install chromium
```

## Usage

```bash
python main.py
```

You'll be prompted for:
- Base date (YYYY-MM-DD)
- Carriage type (pre/on)
- Inland country
- Inland location
- Sea port country
- Sea port location
- Container type (e.g., 20GP, 40GP, 40HC)
- Mode of transport (e.g., Truck, Rail)

## Output

Results are saved to `output/result.json` with fields:
- tariff
- from
- to
- type
- lower_weight / upper_weight
- unit
- currency
- rate
- mode_of_transport
- effective_date
- publishing_date

## Features

✅ Non-headless mode for debugging
✅ Robust wait strategies (no networkidle)
✅ Handles React-based dynamic UI
✅ Supports both standard and custom dropdowns
✅ Network interception for API data capture
✅ Graceful error handling
✅ Clean structured output

## Project Structure

```
hapag_scraper/
├── main.py           # Entry point with CLI input
├── scraper.py        # Playwright automation logic
├── utils.py          # Helper functions
├── requirements.txt  # Dependencies
└── output/           # Results directory
    └── result.json   # Extracted data
```
