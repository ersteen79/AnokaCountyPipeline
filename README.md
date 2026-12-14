# Anoka County Neighborhood Finder

The Anoka County Neighborhood Finder App uses Anoka County data along with Census information and the MN Dept of Education to give new Anoka County residents assistance in finding their ideal neighborhood. 

Behind the app, a Python pipeline extracts raw data from Census ACS 5-year, Anoka County GIS open data, MN Dept of Education, OpenStreetMap, and Census TIGER. It transforms it into one row per census tract and loads it into PostgreSQL and PostGIS, and serves it through a Streamlit app that scores each tract based on the user's input and shows the top matches on a map.

Recommendations are based only on budget and lifestyle preferences. The app never uses race, family status, or other traits protected by the Fair Housing Act in order to prevent steering users towards or away from neighborhoods based on who they are.
