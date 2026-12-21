import logging
import os
import time

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

url = "https://overpass-api.de/api/interpreter"
headers = {"User-Agent": "AnokaCountyPipeline/1.0 (student portfolio project)"}

# south, west, north, east: Anoka County plus about 2 miles on every side
bbox = "45.02,-93.56,45.46,-92.94"

query = f"""
[out:json][timeout:120];
(
  nwr["amenity"~"^(restaurant|bar|pub|cafe|fast_food|nightclub)$"]({bbox});
);
out center tags;
"""
output_path = "data/raw/osm_amenities.json"

for attempt in range(1, 4):
    try:
        logging.info("Querying Overpass API (attempt %s of 3)", attempt)
        response = requests.post(url, data={"data": query}, headers=headers, timeout=180)
        response.raise_for_status()
        break
    except requests.RequestException as error:
        logging.warning("Request failed: %s", type(error).__name__)
        if attempt == 3:
            raise SystemExit("Giving up after 3 attempts")
        time.sleep(30)

count = len(response.json().get("elements", []))

os.makedirs("data/raw", exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    f.write(response.text)

logging.info("Saved %s places to %s", count, output_path)