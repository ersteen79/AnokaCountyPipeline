import logging
import os

import geopandas as gpd
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

# 1. Connect to the database using the settings in .env
load_dotenv()
db_url = URL.create(
    "postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
)
engine = create_engine(db_url)

# 2. Read the clean data
tracts = gpd.read_file("data/clean/tract_features.gpkg")
tracts["school_district_number"] = tracts["school_district_number"].astype(str)

# 3. Rebuild the table from schema.sql, then load the rows
with open("load/schema.sql") as f:
    schema_sql = f.read()

with engine.begin() as conn:
    conn.exec_driver_sql(schema_sql)
    tracts.to_postgis("tract_features", conn, if_exists="append", index=False)
    row_count = conn.execute(text("SELECT COUNT(*) FROM tract_features")).scalar()

logging.info("Loaded %s tracts into tract_features", row_count)

# 4. Save a small snapshot for the deployed app
snapshot = tracts.copy()
snapshot["geometry"] = snapshot.geometry.simplify(10)
snapshot = snapshot.to_crs(epsg=4326)
os.makedirs("data/snapshot", exist_ok=True)
snapshot.to_file("data/snapshot/tract_features.geojson", driver="GeoJSON")
logging.info("Saved snapshot to data/snapshot/tract_features.geojson")