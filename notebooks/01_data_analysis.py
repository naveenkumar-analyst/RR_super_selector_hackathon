
# ============================================================
# RR SUPER SELECTOR - DATA ANALYSIS
# File: 01_data_analysis.py
# Purpose: Load and inspect all 6 datasets
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ------------------------------------------------------------
# STEP 1: PROJECT PATH
# ------------------------------------------------------------

PROJECT_PATH = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_PATH / "data"

print("=" * 60)
print("RR SUPER SELECTOR - DATA ANALYSIS")
print("=" * 60)

# ------------------------------------------------------------
# STEP 2: LOAD DATASETS
# ------------------------------------------------------------

ball = pd.read_csv(DATA_PATH / "ball_by_ball.csv")
matches = pd.read_csv(DATA_PATH / "matches.csv")
competitions = pd.read_csv(DATA_PATH / "competitions.csv")
playing_eleven = pd.read_csv(DATA_PATH / "playing_eleven.csv")
teams = pd.read_csv(DATA_PATH / "teams.csv")
player_mapping = pd.read_csv(
    DATA_PATH / "competition_team_player_mapping.csv"
)

datasets = {
    "Ball by Ball": ball,
    "Matches": matches,
    "Competitions": competitions,
    "Playing Eleven": playing_eleven,
    "Teams": teams,
    "Player Mapping": player_mapping
}

print("\nAll datasets loaded successfully!")

# ------------------------------------------------------------
# STEP 3: DATASET SIZE
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("DATASET SIZE")
print("=" * 60)

for name, df in datasets.items():
    print(f"{name:20s} | Rows: {df.shape[0]:8,} | Columns: {df.shape[1]:3}")

# ------------------------------------------------------------
# STEP 4: COLUMN NAMES
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("DATASET COLUMNS")
print("=" * 60)

for name, df in datasets.items():
    print(f"\n{name}:")
    print(df.columns.tolist())

# ------------------------------------------------------------
# STEP 5: SAMPLE RECORDS
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("SAMPLE DATA")
print("=" * 60)

print("\nBALL BY BALL - FIRST 5 ROWS")
print(ball.head().to_string())

print("\nMATCHES - FIRST 5 ROWS")
print(matches.head().to_string())

print("\nCOMPETITIONS - FIRST 5 ROWS")
print(competitions.head().to_string())

# ------------------------------------------------------------
# STEP 6: MISSING VALUE SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("MISSING VALUE SUMMARY")
print("=" * 60)

for name, df in datasets.items():
    missing = df.isnull().sum()
    missing = missing[missing > 0]

    print(f"\n{name}")

    if missing.empty:
        print("No missing values")
    else:
        print(missing.to_string())

# ------------------------------------------------------------
# STEP 7: DUPLICATE ROW SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("DUPLICATE ROW SUMMARY")
print("=" * 60)

for name, df in datasets.items():
    print(f"{name:20s} | Duplicates: {df.duplicated().sum():,}")

# ------------------------------------------------------------
# STEP 8: MATCH ID VALIDATION
# ------------------------------------------------------------

ball_match_ids = set(ball["match_id"].dropna())
match_ids = set(matches["match_id"].dropna())

print("\n" + "=" * 60)
print("MATCH ID VALIDATION")
print("=" * 60)

print("Unique matches in ball data:", len(ball_match_ids))
print("Unique matches in matches table:", len(match_ids))
print("Ball match IDs missing in matches table:",
      len(ball_match_ids - match_ids))

# ------------------------------------------------------------
# STEP 9: DATE RANGE
# ------------------------------------------------------------

matches["match_date"] = pd.to_datetime(
    matches["match_date"], errors="coerce"
)

print("\n" + "=" * 60)
print("MATCH DATE RANGE")
print("=" * 60)

print("Start date:", matches["match_date"].min())
print("End date:", matches["match_date"].max())

print("\n" + "=" * 60)
print("DATA ANALYSIS COMPLETED")
print("=" * 60)
