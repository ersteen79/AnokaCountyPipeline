import os

import folium
import geopandas as gpd
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from streamlit_folium import st_folium

from scoring import get_engine, recommend

st.set_page_config(page_title="Anoka County Neighborhood Finder", layout="wide")


@st.cache_data
def get_data():
    load_dotenv()
    if os.getenv("USE_SNAPSHOT") or not os.getenv("DB_HOST"):
        shapes = gpd.read_file("data/snapshot/tract_features.geojson")
    else:
        shapes = gpd.read_postgis(
            "SELECT * FROM tract_features", get_engine(), geom_col="geometry"
        ).to_crs(epsg=4326)
    tracts = pd.DataFrame(shapes.drop(columns="geometry"))
    return tracts, shapes[["geoid", "geometry"]]


def money(value):
    return "No data" if pd.isna(value) else f"${value:,.0f}"


tracts, shapes = get_data()

st.title("Anoka County Neighborhood Finder")
st.write("Find Anoka County, MN neighborhoods (census tracts) that fit your budget and lifestyle.")

# Inputs in the sidebar
with st.sidebar:
    st.header("Your preferences")
    mode = st.radio("Rent or buy?", ["Rent", "Buy"])
    if mode == "Rent":
        budget = st.number_input("Max monthly rent ($)", min_value=0, value=1500, step=50)
    else:
        budget = st.number_input("Max home price ($)", min_value=0, value=350000, step=10000)
    park_weight = st.slider("How much do parks matter?", 0, 5, 3)
    dining_weight = st.slider("How much do dining and nightlife matter?", 0, 5, 3)
    district_options = ["No preference"] + sorted(tracts["school_district"].unique())
    district_choice = st.selectbox("School district", district_options)

school_district = None if district_choice == "No preference" else district_choice

results = recommend(
    tracts,
    mode=mode.lower(),
    budget=budget,
    park_weight=park_weight,
    dining_weight=dining_weight,
    school_district=school_district,
)

# Results
if results.empty:
    st.warning("No neighborhoods match. Try a higher budget or 'No preference' for school district.")
else:
    results["rank"] = range(1, len(results) + 1)
    left, right = st.columns(2)

    with left:
        st.subheader(f"Your top {len(results)} matches")
        for _, row in results.iterrows():
            short_name = row["tract_name"].split(";")[0]
            title = f"{row['rank']}. {short_name} | match score {row['score']:.0%}"
            with st.expander(title, expanded=(row["rank"] == 1)):
                c1, c2, c3 = st.columns(3)
                c1.metric("Median rent", money(row["median_rent"]))
                c2.metric("Median home value", money(row["median_home_value"]))
                c3.metric("Dining within 2 mi", int(row["dining_count_2mi"]))
                st.write(f"Nearest park: {row['park_distance_m'] / 1609:.1f} mi")
                st.write(f"School district: {row['school_district']}")

    with right:
        m = folium.Map(location=[45.25, -93.25], zoom_start=10, tiles="OpenStreetMap")
        folium.GeoJson(
            shapes,
            style_function=lambda feature: {"color": "#888888", "weight": 1, "fillOpacity": 0.05},
        ).add_to(m)
        top_shapes = shapes.merge(results[["geoid", "rank"]], on="geoid")
        folium.GeoJson(
            top_shapes,
            style_function=lambda feature: {"color": "#1f6feb", "weight": 2, "fillOpacity": 0.5},
            tooltip=folium.GeoJsonTooltip(fields=["rank"], aliases=["Match #"]),
        ).add_to(m)
        st_folium(m, height=550, use_container_width=True)

st.divider()
st.caption(
    "Data: U.S. Census ACS 5-year estimates (2023), Census TIGER/Line, Anoka County GIS, "
    "Minnesota Dept. of Education, OpenStreetMap. Estimates have margins of error. "
    "Matches use only budget and lifestyle preferences, never personal or demographic traits."
)