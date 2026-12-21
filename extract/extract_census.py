import os
from dotenv import load_dotenv
import requests

load_dotenv()
api_key = os.getenv("CENSUS_API_KEY")

url = "https://api.census.gov/data/2023/acs/acs5"
params = {
    "get": "NAME,B25064_001E,B25077_001E",
    "for": "tract:*",
    "in": "state:27 county:003",
    "key": api_key,
}
response = requests.get(url, params=params)
print(response.status_code)

os.makedirs("data/raw", exist_ok=True)

with open("data/raw/census_data.json", "w") as f:
    f.write(response.text)

print("Census data saved to data/raw/census_data.json")