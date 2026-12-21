import json

import numpy as np
import pandas as pd
import geopandas as gpd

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

# 6. Load tract boundaries and keep only Anoka County
tracts = gpd.read_file("data/raw/tl_2023_27_tract.zip")
tracts = tracts[tracts["COUNTYFP"] == "003"]
tracts = tracts[["GEOID", "geometry"]].rename(columns={"GEOID": "geoid"})

# 7. Put every map layer in the same coordinate system
tracts = tracts.to_crs(epsg=26915)

# 8. Join the Census numbers onto the shapes
tract_features = tracts.merge(census, on="geoid", how="left")

# 9. Quality checks
print("Tracts:", len(tract_features))
print("Duplicate GEOIDs:", tract_features["geoid"].duplicated().sum())
print("Tracts with no Census match:", tract_features["tract_name"].isna().sum())
print("CRS:", tract_features.crs)

assert len(tract_features) == len(census), "Tract and Census row counts don't match"