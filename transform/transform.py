import json
import os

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
assert len(tract_features) == len(census), "Tract and Census row counts don't match"

# 10. One center point per tract
centroids = tract_features[["geoid", "geometry"]].copy()
centroids["geometry"] = centroids.geometry.centroid

# 11. Parks: distance to the nearest park
parks = gpd.read_file("data/raw/city_parks.geojson").to_crs(epsg=26915)
nearest = gpd.sjoin_nearest(centroids, parks[["geometry"]], distance_col="park_distance_m")
nearest = nearest.drop_duplicates("geoid")
tract_features = tract_features.merge(nearest[["geoid", "park_distance_m"]], on="geoid", how="left")

# 12. Turn OSM places into map points
with open("data/raw/osm_amenities.json", encoding="utf-8") as f:
    osm = json.load(f)

rows = []
for element in osm["elements"]:
    lat = element.get("lat") or element.get("center", {}).get("lat")
    lon = element.get("lon") or element.get("center", {}).get("lon")
    if lat is None or lon is None:
        continue
    amenity = element.get("tags", {}).get("amenity")
    rows.append({"amenity": amenity, "lat": lat, "lon": lon})

places = pd.DataFrame(rows)
places = gpd.GeoDataFrame(
    places,
    geometry=gpd.points_from_xy(places["lon"], places["lat"]),
    crs="EPSG:4326",
).to_crs(epsg=26915)

# 13. Dining: count places within 2 miles of each tract center
circles = centroids.copy()
circles["geometry"] = circles.geometry.buffer(3219)
joined = gpd.sjoin(places, circles, predicate="within")
counts = joined.groupby("geoid").size().rename("dining_count_2mi")
tract_features = tract_features.merge(counts, on="geoid", how="left")
tract_features["dining_count_2mi"] = tract_features["dining_count_2mi"].fillna(0).astype(int)

# 14. School districts
districts = gpd.read_file("data/raw/mde_school_districts.geojson").to_crs(epsg=26915)
districts = districts[["sdnumber", "prefname", "geometry"]].rename(columns={
    "sdnumber": "school_district_number",
    "prefname": "school_district",
})

# Cut each tract into pieces where it overlaps each district
pieces = gpd.overlay(tract_features[["geoid", "geometry"]], districts, how="intersection")
pieces["overlap_area"] = pieces.geometry.area

# Keep the biggest piece for each tract
pieces = pieces.sort_values("overlap_area", ascending=False).drop_duplicates("geoid")

tract_features = tract_features.merge(
    pieces[["geoid", "school_district_number", "school_district"]],
    on="geoid",
    how="left",
)

# 15. Scale features to 0-1 so they can be compared
def min_max(series):
    return (series - series.min()) / (series.max() - series.min())

tract_features["park_score"] = 1 - min_max(tract_features["park_distance_m"])
tract_features["dining_score"] = min_max(tract_features["dining_count_2mi"])

# 16. Data quality checks
assert tract_features["geoid"].is_unique, "Duplicate tracts"
assert len(tract_features) == 90, "Expected 90 Anoka County tracts"
assert (tract_features["park_distance_m"] >= 0).all(), "Negative park distance"
assert tract_features["park_score"].between(0, 1).all(), "park_score out of range"
assert tract_features["dining_score"].between(0, 1).all(), "dining_score out of range"
assert tract_features["school_district"].notna().all(), "Tract missing a school district"
assert (tract_features["median_home_value"].dropna() > 0).all(), "Impossible home value"

# 17. Save the clean table
os.makedirs("data/clean", exist_ok=True)
output_path = "data/clean/tract_features.gpkg"
tract_features.to_file(output_path, driver="GPKG")
print(f"Saved {len(tract_features)} tracts to {output_path}")