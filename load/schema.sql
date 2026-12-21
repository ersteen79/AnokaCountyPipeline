CREATE EXTENSION IF NOT EXISTS postgis;

DROP TABLE IF EXISTS tract_features;

CREATE TABLE tract_features (
    geoid                  CHAR(11) PRIMARY KEY,
    tract_name             TEXT NOT NULL,
    median_rent            NUMERIC,
    median_home_value      NUMERIC,
    park_distance_m        DOUBLE PRECISION NOT NULL,
    dining_count_2mi       INTEGER NOT NULL,
    park_score             DOUBLE PRECISION CHECK (park_score BETWEEN 0 AND 1),
    dining_score           DOUBLE PRECISION CHECK (dining_score BETWEEN 0 AND 1),
    school_district_number TEXT,
    school_district        TEXT NOT NULL,
    geometry               geometry(Geometry, 26915) NOT NULL
);

CREATE INDEX tract_features_geometry_idx
    ON tract_features USING GIST (geometry);