import logging
import os
import time

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

url = "https://enterprise.gisdata.mn.gov/aghost/rest/services/us_mn_state_mde/bdry_school_district_boundaries/FeatureServer/0/query"
params = {
    "where": "1=1",
    "outFields": "*",
    "outSR": "4326",
    "f": "geojson",
}
output_path = "data/raw/mde_school_districts.geojson"

for attempt in range(1, 4):
    try:
        logging.info("Downloading school districts (attempt %s of 3)", attempt)
        response = requests.get(url, params=params, timeout=120)
        response.raise_for_status()
        break
    except requests.RequestException as error:
        logging.warning("Download failed: %s", type(error).__name__)
        if attempt == 3:
            raise SystemExit("Giving up after 3 attempts")
        time.sleep(5)

data = response.json()
count = len(data.get("features", []))
if data.get("exceededTransferLimit"):
    logging.warning("Hit the server's record limit; some districts are missing")

os.makedirs("data/raw", exist_ok=True)
with open(output_path, "w") as f:
    f.write(response.text)

logging.info("Saved %s districts to %s", count, output_path)