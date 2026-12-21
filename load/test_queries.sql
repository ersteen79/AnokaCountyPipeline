-- 1. Five most affordable tracts to buy in
SELECT geoid, tract_name, median_home_value
FROM tract_features
WHERE median_home_value IS NOT NULL
ORDER BY median_home_value ASC
LIMIT 5;

-- 2. Five tracts closest to a park
SELECT geoid, school_district, ROUND(park_distance_m) AS meters_to_park
FROM tract_features
ORDER BY park_distance_m ASC
LIMIT 5;

-- 3. Summary by school district
SELECT school_district,
       COUNT(*) AS tracts,
       ROUND(AVG(median_home_value)) AS avg_home_value,
       ROUND(AVG(dining_count_2mi), 1) AS avg_dining_places
FROM tract_features
GROUP BY school_district
ORDER BY tracts DESC;

-- 4. PostGIS: which tract is Anoka's downtown in?
SELECT geoid, tract_name
FROM tract_features
WHERE ST_Contains(
    geometry,
    ST_Transform(ST_SetSRID(ST_MakePoint(-93.387, 45.198), 4326), 26915)
);

-- 5. PostGIS: the five largest tracts by area
SELECT geoid, ROUND((ST_Area(geometry) / 2589988)::numeric, 1) AS square_miles
FROM tract_features
ORDER BY ST_Area(geometry) DESC
LIMIT 5;