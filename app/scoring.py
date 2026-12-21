import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine


def get_engine():
    load_dotenv()
    db_url = URL.create(
        "postgresql+psycopg",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
    )
    return create_engine(db_url)


def load_tracts(engine):
    query = """
        SELECT geoid, tract_name, median_rent, median_home_value,
               park_distance_m, dining_count_2mi, park_score, dining_score,
               school_district
        FROM tract_features
    """
    return pd.read_sql(query, engine)


def make_reason(row, cost_column):
    cost_label = "rent" if cost_column == "median_rent" else "home value"
    park_miles = row["park_distance_m"] / 1609
    return (
        f"Median {cost_label} ${row[cost_column]:,.0f}; "
        f"nearest park {park_miles:.1f} mi; "
        f"{row['dining_count_2mi']} dining spots within 2 mi; "
        f"{row['school_district']}"
    )


def recommend(tracts, mode, budget, park_weight, dining_weight, school_district=None, top_n=5):
    # 1. Filter: budget first, then school district
    cost_column = "median_rent" if mode == "rent" else "median_home_value"
    results = tracts[tracts[cost_column] <= budget].copy()
    if school_district:
        results = results[results["school_district"] == school_district]

    # 2. Score: weighted average of the 0-1 features
    total_weight = park_weight + dining_weight
    if total_weight == 0:
        results["score"] = 0.0
    else:
        results["score"] = (
            park_weight * results["park_score"]
            + dining_weight * results["dining_score"]
        ) / total_weight

    # 3. Rank, keep the top few, and explain each one
    results = results.sort_values(["score", cost_column], ascending=[False, True]).head(top_n)
    results["reason"] = [make_reason(row, cost_column) for _, row in results.iterrows()]
    return results


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 120)
    tracts = load_tracts(get_engine())

    personas = [
        {"name": "Renter who loves dining out", "mode": "rent", "budget": 1500,
         "park_weight": 1, "dining_weight": 5},
        {"name": "Buyer who wants parks", "mode": "buy", "budget": 350000,
         "park_weight": 5, "dining_weight": 0},
        {"name": "Buyer, Centennial schools, balanced", "mode": "buy", "budget": 450000,
         "park_weight": 3, "dining_weight": 3,
         "school_district": "Centennial Public School District"},
    ]

    for persona in personas:
        name = persona.pop("name")
        print(f"\n=== {name} ===")
        top = recommend(tracts, **persona)
        print(top[["tract_name", "score", "reason"]].to_string(index=False))