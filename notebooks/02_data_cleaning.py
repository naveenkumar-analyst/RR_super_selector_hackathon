
# ============================================================
# RR SUPER SELECTOR - DATA CLEANING
# File: 02_data_cleaning.py
# Purpose: Validate data and prepare eligible match records
# ============================================================

import pandas as pd
from pathlib import Path

# ------------------------------------------------------------
# STEP 1: PROJECT PATH
# ------------------------------------------------------------

PROJECT_PATH = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_PATH / "data"
OUTPUT_PATH = PROJECT_PATH / "outputs"

OUTPUT_PATH.mkdir(exist_ok=True)

print("=" * 60)
print("RR SUPER SELECTOR - DATA CLEANING")
print("=" * 60)

# ------------------------------------------------------------
# STEP 2: LOAD REQUIRED DATASETS
# ------------------------------------------------------------

ball = pd.read_csv(DATA_PATH / "ball_by_ball.csv")
matches = pd.read_csv(DATA_PATH / "matches.csv")
competitions = pd.read_csv(DATA_PATH / "competitions.csv")

print("\nDatasets loaded successfully!")

# ------------------------------------------------------------
# STEP 3: CHECK REQUIRED COLUMNS
# ------------------------------------------------------------

required_ball_columns = [
    "match_id",
    "innings",
    "striker_id",
    "bowler_id"
]

required_match_columns = [
    "match_id",
    "comp_id",
    "match_date"
]

required_comp_columns = [
    "comp_id",
    "comp_name",
    "match_format",
    "season"
]

print("\nChecking required columns...")

for column in required_ball_columns:
    if column not in ball.columns:
        raise ValueError(f"Ball dataset missing column: {column}")

for column in required_match_columns:
    if column not in matches.columns:
        raise ValueError(f"Matches dataset missing column: {column}")

for column in required_comp_columns:
    if column not in competitions.columns:
        raise ValueError(f"Competitions dataset missing column: {column}")

print("Required columns are available!")

# ------------------------------------------------------------
# STEP 4: BASIC DATA VALIDATION
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("BASIC DATA VALIDATION")
print("=" * 60)

print("Ball dataset duplicate rows:", ball.duplicated().sum())
print("Matches dataset duplicate rows:", matches.duplicated().sum())
print("Competitions duplicate rows:", competitions.duplicated().sum())

print("\nMissing match IDs in ball data:",
      ball["match_id"].isna().sum())

print("Missing match IDs in matches:",
      matches["match_id"].isna().sum())

print("Missing competition IDs in matches:",
      matches["comp_id"].isna().sum())

# ------------------------------------------------------------
# STEP 5: MATCH DATE CLEANING
# ------------------------------------------------------------

matches["match_date"] = pd.to_datetime(
    matches["match_date"],
    errors="coerce"
)

print("\nInvalid match dates:",
      matches["match_date"].isna().sum())

# ------------------------------------------------------------
# STEP 6: ADD COMPETITION INFORMATION
# ------------------------------------------------------------

matches = matches.merge(
    competitions[[
        "comp_id",
        "comp_name",
        "match_format",
        "season"
    ]],
    on="comp_id",
    how="left",
    validate="many_to_one"
)

print("\nCompetition information merged!")

print("\nCompetition formats:")
print(matches["match_format"].value_counts(dropna=False))

print("\nCompetition names:")
print(matches["comp_name"].value_counts().head(20))

# ------------------------------------------------------------
# STEP 7: FILTER MATCHES FROM 2022 ONWARDS
# ------------------------------------------------------------

matches_2022 = matches[
    matches["match_date"] >= "2022-01-01"
].copy()

print("\nMatches from 2022 onwards:",
      len(matches_2022))

# ------------------------------------------------------------
# STEP 8: IDENTIFY IPL AND T20I MATCHES
# ------------------------------------------------------------

# T20I matches
t20i_matches = matches_2022[
    matches_2022["match_format"].astype(str).str.upper() == "T20I"
].copy()

# IPL matches
ipl_matches = matches_2022[
    matches_2022["comp_name"].astype(str).str.contains(
        "Indian Premier League|IPL",
        case=False,
        na=False
    )
].copy()

# Combine IPL and T20I matches
eligible_matches = pd.concat(
    [ipl_matches, t20i_matches],
    ignore_index=True
)

# Remove duplicate match IDs if any
eligible_matches = eligible_matches.drop_duplicates(
    subset=["match_id"]
)

print("\n" + "=" * 60)
print("ELIGIBLE MATCH SUMMARY")
print("=" * 60)

print("IPL matches:", len(ipl_matches))
print("T20I matches:", len(t20i_matches))
print("Total eligible matches:", len(eligible_matches))

print("\nEligible competition names:")
print(eligible_matches["comp_name"].value_counts())

# ------------------------------------------------------------
# STEP 9: FILTER BALL-BY-BALL DATA
# ------------------------------------------------------------

eligible_match_ids = set(
    eligible_matches["match_id"].dropna()
)

ball_eligible = ball[
    ball["match_id"].isin(eligible_match_ids)
].copy()

print("\nEligible ball-by-ball records:",
      len(ball_eligible))

print("Eligible unique matches in ball data:",
      ball_eligible["match_id"].nunique())

# ------------------------------------------------------------
# STEP 10: SAVE PREPARED DATA
# ------------------------------------------------------------

eligible_matches.to_csv(
    OUTPUT_PATH / "eligible_matches.csv",
    index=False
)

ball_eligible.to_csv(
    OUTPUT_PATH / "eligible_ball_by_ball.csv",
    index=False
)

print("\nFiles saved successfully!")

print("Saved:",
      OUTPUT_PATH / "eligible_matches.csv")

print("Saved:",
      OUTPUT_PATH / "eligible_ball_by_ball.csv")

# ------------------------------------------------------------
# STEP 11: FINAL SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("DATA CLEANING COMPLETED")
print("=" * 60)

print("Eligible matches:", len(eligible_matches))
print("Eligible ball records:", len(ball_eligible))

print("\nNext step:")
print("Inspect pressure indicators and delivery logic.")
