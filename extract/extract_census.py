import logging
import os
import time

import requests
from dotenv import load_dotenv

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
)

load_dotenv()
api_key = os.getenv("CENSUS_API_KEY")
if not api_key:
    raise SystemExit("CENSUS_API_KEY not found in environment variables. Please set it in your .env file.")

url = "https://api.census.gov/data/2023/acs/acs5"

params = {
    "get": "NAME,B25064_001E,B25077_001E",
    "for": "tract:*",
    "in": "state:27 county:003",
    "key": api_key,
}
output_path = "data/raw/census_data.json"

for attempt in range(1, 4):
    try:
        logging.info("Requesting Census data (attempt %s of 3)", attempt)
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        break
    except requests.exceptions.RequestException as error:
        logging.warning("Request failed: %s", 
        type(error).__name__)
        if attempt == 3:
            raise SystemExit("Failed to retrieve Census data after 3 attempts.")
        time.sleep(5) 

os.makedirs("data/raw", exist_ok=True)
with open(output_path, "w") as f:
    f.write(response.text)

logging.info("Saved %s rows to %s",
             len(response.json()), output_path)