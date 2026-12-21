import json

import numpy as np
import pandas as pd

# 1. Load the raw file
with open("data/raw/census_data.json") as f:
    raw = json.load(f)

census = pd.DataFrame(raw[1:], columns=raw[0])

# 2. Give the columns readable names
census = census.rename(columns={
    "NAME": "tract_name",
    "B25064_001E": "median_rent",
    "B25077_001E": "median_home_value",
})

# 3. Build the GEOID
census["geoid"] = census["state"] + census["county"] + census["tract"]

# 4. Turn text into numbers, and Census "no data" codes into NaN
for col in ["median_rent", "median_home_value"]:
    census[col] = pd.to_numeric(census[col])
    census.loc[census[col] < 0, col] = np.nan

# 5. Keep only the columns we need
census = census[["geoid", "tract_name", "median_rent", "median_home_value"]]

print(census.head())
print(census.dtypes)
print(census.isna().sum())