import logging
import os
import time

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

url = "https://www2.census.gov/geo/tiger/TIGER2023/TRACT/tl_2023_27_tract.zip"
output_path = "data/raw/tl_2023_27_tract.zip"

for attempt in range(1, 4):
    try:
        logging.info("Downloading tract shapefile (attempt %s of 3)", attempt)
        response = requests.get(url, timeout=120)
        response.raise_for_status()
        break
    except requests.RequestException as error:
        logging.warning("Download failed: %s", type(error).__name__)
        if attempt == 3:
            raise SystemExit("Giving up after 3 attempts")
        time.sleep(5)

os.makedirs("data/raw", exist_ok=True)
with open(output_path, "wb") as f:
    f.write(response.content)

size_mb = len(response.content) / 1_000_000
logging.info("Saved %.1f MB to %s", size_mb, output_path)