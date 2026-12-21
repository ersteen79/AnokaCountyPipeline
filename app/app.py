import streamlit as st

from scoring import get_engine, load_tracts, recommend

st.set_page_config(page_title="Anoka County Neighborhood Finder", layout="wide")


@st.cache_data
def get_tracts():
    return load_tracts(get_engine())


tracts = get_tracts()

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
    st.subheader(f"Your top {len(results)} matches")
    for rank, (_, row) in enumerate(results.iterrows(), start=1):
        short_name = row["tract_name"].split(";")[0]
        st.markdown(f"**{rank}. {short_name}** | match score {row['score']:.0%}")
        st.caption(row["reason"])

st.divider()
st.caption(
    "Data: U.S. Census ACS 5-year estimates (2023), Census TIGER/Line, Anoka County GIS, "
    "Minnesota Dept. of Education, OpenStreetMap. Estimates have margins of error. "
    "Matches use only budget and lifestyle preferences, never personal or demographic traits."
)