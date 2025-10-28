import os
import requests
from datetime import datetime, UTC
from playwright.sync_api import sync_playwright
from django.conf import settings
from .models import ISSOverpassEvent
from dotenv import load_dotenv
import json
from django.conf import settings
from pathlib import Path

load_dotenv() 

# City coordinates
CITIES = {
    "Bangalore": {"lat": 12.9716, "lng": 77.5946},
    "Chennai": {"lat": 13.0827, "lng": 80.2707},
    "Delhi": {"lat": 28.6139, "lng": 77.2090},
}

# 🛰️ API constants
SAT_ID = 25544  # ISS NORAD ID
N2YO_API_KEY = os.getenv("N2YO_API_KEY")
API_URL_TEMPLATE = (
    "https://api.n2yo.com/rest/v1/satellite/visualpasses/"
    "{id}/{lat}/{lng}/0/10/30?apiKey={key}"
)




# --------------------------
# Fetch from N2YO REST API
# --------------------------
def fetch_from_n2yo():
    """Fetch ISS pass data from N2YO API (live data)."""
    if not N2YO_API_KEY:
        raise RuntimeError(
            "Missing N2YO_API_KEY. Please set it in your environment or .env file."
        )

    all_data = []

    for city, coords in CITIES.items():
        url = API_URL_TEMPLATE.format(
            id=SAT_ID, lat=coords["lat"], lng=coords["lng"], key=N2YO_API_KEY
        )

        try:
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            data = response.json()

            for p in data.get("passes", []):
                all_data.append(
                    {
                        "location": city,
                        "start_time": datetime.fromtimestamp(p["startUTC"], tz=UTC),
                        "end_time": datetime.fromtimestamp(p["endUTC"], tz=UTC),
                        "max_elevation": float(p["maxEl"]),
                        "duration": int(p["duration"]),
                        "visibility": p.get("vis", "Unknown"),
                    }
                )

        except (requests.RequestException, ValueError) as e:
            print(f"[API ERROR] Failed to fetch {city}: {e}")

    return all_data


# --------------------------
# Fallback: Playwright scraper
# --------------------------
def fetch_from_playwright(headless=True):
    """Scrape ISS pass data using Playwright if the API fails."""
    all_data = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=headless,
            args=["--disable-gpu", "--no-sandbox"],
        )
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()

        for city in CITIES.keys():
            try:
                print(f"🌐 Scraping ISS passes for {city}...")
                # ⚠️ Typo fixed here: "domcotenetloaded" → "domcontentloaded"
                page.goto(
                    f"https://www.n2yo.com/passes/?s={SAT_ID}&city={city}",
                    wait_until="domcontentloaded",
                    timeout=60000,
                )

                page.wait_for_selector("table", timeout=10000)
                rows = page.locator("table tr")
                row_count = rows.count()

                for i in range(1, row_count):  # skip header
                    row = rows.nth(i)
                    cols = row.locator("td")
                    col_count = cols.count()

                    texts = []
                    for j in range(col_count):
                        text = cols.nth(j).inner_text().strip()
                        texts.append(text)

                    if len(texts) >= 5:
                        try:
                            start_time = datetime.strptime(
                                texts[0], "%Y-%m-%d %H:%M:%S"
                            )
                            end_time = datetime.strptime(texts[1], "%Y-%m-%d %H:%M:%S")
                            duration = int(texts[2])
                            max_elevation = float(texts[3])
                            visibility = texts[4]

                            all_data.append(
                                {
                                    "location": city,
                                    "start_time": start_time,
                                    "end_time": end_time,
                                    "max_elevation": max_elevation,
                                    "duration": duration,
                                    "visibility": visibility,
                                }
                            )
                        except ValueError:
                            continue

            except Exception as e:
                print(f"[SCRAPER ERROR] Failed for {city}: {e}")

        context.close()
        browser.close()

    return all_data


# --------------------------
# Save to database
# --------------------------
def save_iss_passes(data):
    """Save fetched ISS pass data into the database."""
    if not data:
        print(" No ISS pass data to save.")
        return

    created_count = 0

    for item in data:
        _, created = ISSOverpassEvent.objects.update_or_create(
            location=item["location"],
            start_time=item["start_time"],
            defaults={
                "end_time": item["end_time"],
                "max_elevation": item["max_elevation"],
                "duration": item["duration"],
                "visibility": item["visibility"],
            },
        )
        if created:
            created_count += 1

    print(f"Saved/updated {len(data)} records ({created_count} new).")
    


def save_passes_to_json(data):
    """Save fetched ISS pass data into a JSON file."""
    output_path = Path(settings.PASSES_JSON)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({"passes": data}, f, indent=4, default=str)

    print(f"Saved {len(data)} ISS passes to {output_path}")

