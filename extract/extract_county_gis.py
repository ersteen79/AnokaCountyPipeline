import logging
import os
import time

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

base_url = "https://gis.anokacountymn.gov/anoka_gis/rest/services/OpenData_Parks_Trails/MapServer"
layers = {
    "city_parks": 2,
}
params = {
    "where": "1=1",
    "outFields": "*",
    "outSR": "4326",
    "f": "geojson",
}

os.makedirs("data/raw", exist_ok=True)

for name, layer_id in layers.items():
    url = f"{base_url}/{layer_id}/query"
    for attempt in range(1, 4):
        try:
            logging.info("Downloading %s (attempt %s of 3)", name, attempt)
            response = requests.get(url, params=params, timeout=60)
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
        logging.warning("%s hit the 1000-record limit; some features are missing", name)

    output_path = f"data/raw/{name}.geojson"
    with open(output_path, "w") as f:
        f.write(response.text)
    logging.info("Saved %s features to %s", count, output_path)