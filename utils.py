import json
import os


def save_to_json(data, filename="output/result.json"):
    """Save data to JSON file, creating directory if needed."""
    dir_path = os.path.dirname(filename)
    if dir_path:
        os.makedirs(dir_path, exist_ok=True)

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    return filename


def get_user_input():
    """Prompt user for all required inputs."""
    print("\n=== Hapag-Lloyd Inland Tariff Scraper ===\n")

    inputs = {
        "base_date": input("Enter base date (YYYY-MM-DD): ").strip(),
        "carriage_type": input("Enter carriage type (pre/on): ").strip().lower(),
        "inland_country": input("Enter inland country: ").strip(),
        "inland_location": input("Enter inland location: ").strip(),
        "sea_country": input("Enter sea port country: ").strip(),
        "sea_location": input("Enter sea port location: ").strip(),
        "container_type": input("Enter container type (e.g., 20GP, 40GP, 40HC): ").strip(),
        "mode_of_transport": input("Enter mode of transport (e.g., Truck, Rail): ").strip(),
    }

    # Validate carriage type
    if inputs["carriage_type"] not in ["pre", "on"]:
        raise ValueError("Carriage type must be 'pre' or 'on'")

    return inputs
