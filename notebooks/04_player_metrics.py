
# ============================================================
# RR SUPER SELECTOR
# FILE: 04_player_metrics.py
# PURPOSE: Calculate pressure and normal player metrics
# ============================================================

import pandas as pd
import numpy as np
from pathlib import Path

# ------------------------------------------------------------
# STEP 1: PATHS
# ------------------------------------------------------------

PROJECT_PATH = Path(__file__).resolve().parent.parent
OUTPUT_PATH = PROJECT_PATH / "outputs"

PRESSURE_FILE = OUTPUT_PATH / "pressure_deliveries.csv"

# ------------------------------------------------------------
# STEP 2: LOAD DATA
# ------------------------------------------------------------

df = pd.read_csv(PRESSURE_FILE, low_memory=False)

print("Total deliveries:", len(df))

# ------------------------------------------------------------
# STEP 3: BASIC CLEANING
# ------------------------------------------------------------

for col in ["runs", "team_runs", "extras_2_runs",
            "automatic_extra_runs", "is_legal_ball",
            "pressure_flag"]:

    df[col] = pd.to_numeric(
        df[col], errors="coerce"
    ).fillna(0)

df["is_wicket"] = (
    df["is_wicket"]
    .fillna(False)
    .astype(bool)
    .astype(int)
)

# ------------------------------------------------------------
# STEP 4: BOWLER WICKET CREDIT
# ------------------------------------------------------------

bowler_wicket_types = [
    "Caught",
    "Bowled",
    "LBW",
    "Stump",
    "Hit Wicket"
]

df["bowler_wicket"] = (
    df["is_wicket"]
    & df["dismissal_type"].isin(bowler_wicket_types)
).astype(int)

# ------------------------------------------------------------
# STEP 5: BATTER BASIC METRICS
# ------------------------------------------------------------

df["batter_ball"] = df["is_legal_ball"]

df["is_four"] = (
    df["runs"] == 4
).astype(int)

df["is_six"] = (
    df["runs"] == 6
).astype(int)

# ------------------------------------------------------------
# STEP 6: PRESSURE / NORMAL SPLIT
# ------------------------------------------------------------

pressure_bat = df[df["pressure_flag"] == 1].copy()
normal_bat = df[df["pressure_flag"] == 0].copy()

# ------------------------------------------------------------
# STEP 7: BATTER PRESSURE METRICS
# ------------------------------------------------------------

bat_pressure = (
    pressure_bat.groupby(["striker_id", "striker_name"])
    .agg(
        pressure_runs=("runs", "sum"),
        pressure_balls=("batter_ball", "sum"),
        pressure_fours=("is_four", "sum"),
        pressure_sixes=("is_six", "sum"),
        pressure_dismissals=("is_wicket", "sum"),
        pressure_matches=("match_id", "nunique")
    )
    .reset_index()
)

bat_pressure["pressure_strike_rate"] = np.where(
    bat_pressure["pressure_balls"] > 0,
    bat_pressure["pressure_runs"] * 100
    / bat_pressure["pressure_balls"],
    0
)

# ------------------------------------------------------------
# STEP 8: BATTER NORMAL METRICS
# ------------------------------------------------------------

bat_normal = (
    normal_bat.groupby(["striker_id", "striker_name"])
    .agg(
        normal_runs=("runs", "sum"),
        normal_balls=("batter_ball", "sum"),
        normal_fours=("is_four", "sum"),
        normal_sixes=("is_six", "sum"),
        normal_dismissals=("is_wicket", "sum"),
        normal_matches=("match_id", "nunique")
    )
    .reset_index()
)

bat_normal["normal_strike_rate"] = np.where(
    bat_normal["normal_balls"] > 0,
    bat_normal["normal_runs"] * 100
    / bat_normal["normal_balls"],
    0
)

# ------------------------------------------------------------
# STEP 9: COMBINE BATTER METRICS
# ------------------------------------------------------------

bat_metrics = bat_pressure.merge(
    bat_normal,
    on=["striker_id", "striker_name"],
    how="outer"
)

bat_metrics = bat_metrics.fillna(0)

bat_metrics["total_runs"] = (
    bat_metrics["pressure_runs"]
    + bat_metrics["normal_runs"]
)

bat_metrics["total_balls"] = (
    bat_metrics["pressure_balls"]
    + bat_metrics["normal_balls"]
)

bat_metrics["total_strike_rate"] = np.where(
    bat_metrics["total_balls"] > 0,
    bat_metrics["total_runs"] * 100
    / bat_metrics["total_balls"],
    0
)

# ------------------------------------------------------------
# STEP 10: CORRECTED BOWLER RUNS CONCEDED
# ------------------------------------------------------------

# Batter runs + automatic wide/no-ball penalty
# Byes and legbyes are not charged to bowler
# extras_2_runs included for recorded additional extras

df["bowler_runs_conceded"] = (
    df["runs"]
    + df["automatic_extra_runs"]
    + df["extras_2_runs"]
).clip(lower=0)

df["bowler_legal_ball"] = df["is_legal_ball"]

pressure_bowl = df[df["pressure_flag"] == 1].copy()
normal_bowl = df[df["pressure_flag"] == 0].copy()

# ------------------------------------------------------------
# STEP 11: BOWLER PRESSURE METRICS
# ------------------------------------------------------------

bowl_pressure = (
    pressure_bowl.groupby(["bowler_id", "bowler_name"])
    .agg(
        pressure_bowler_runs=("bowler_runs_conceded", "sum"),
        pressure_bowler_balls=("bowler_legal_ball", "sum"),
        pressure_wickets=("bowler_wicket", "sum"),
        pressure_bowler_matches=("match_id", "nunique")
    )
    .reset_index()
)

bowl_pressure["pressure_economy"] = np.where(
    bowl_pressure["pressure_bowler_balls"] > 0,
    bowl_pressure["pressure_bowler_runs"] * 6
    / bowl_pressure["pressure_bowler_balls"],
    0
)

bowl_pressure["pressure_wickets_per_100_balls"] = np.where(
    bowl_pressure["pressure_bowler_balls"] > 0,
    bowl_pressure["pressure_wickets"] * 100
    / bowl_pressure["pressure_bowler_balls"],
    0
)

# ------------------------------------------------------------
# STEP 12: BOWLER NORMAL METRICS
# ------------------------------------------------------------

bowl_normal = (
    normal_bowl.groupby(["bowler_id", "bowler_name"])
    .agg(
        normal_bowler_runs=("bowler_runs_conceded", "sum"),
        normal_bowler_balls=("bowler_legal_ball", "sum"),
        normal_wickets=("bowler_wicket", "sum"),
        normal_bowler_matches=("match_id", "nunique")
    )
    .reset_index()
)

bowl_normal["normal_economy"] = np.where(
    bowl_normal["normal_bowler_balls"] > 0,
    bowl_normal["normal_bowler_runs"] * 6
    / bowl_normal["normal_bowler_balls"],
    0
)

bowl_normal["normal_wickets_per_100_balls"] = np.where(
    bowl_normal["normal_bowler_balls"] > 0,
    bowl_normal["normal_wickets"] * 100
    / bowl_normal["normal_bowler_balls"],
    0
)

# ------------------------------------------------------------
# STEP 13: COMBINE BOWLER METRICS
# ------------------------------------------------------------

bowl_metrics = bowl_pressure.merge(
    bowl_normal,
    on=["bowler_id", "bowler_name"],
    how="outer"
)

bowl_metrics = bowl_metrics.fillna(0)

bowl_metrics["total_bowler_runs"] = (
    bowl_metrics["pressure_bowler_runs"]
    + bowl_metrics["normal_bowler_runs"]
)

bowl_metrics["total_bowler_balls"] = (
    bowl_metrics["pressure_bowler_balls"]
    + bowl_metrics["normal_bowler_balls"]
)

bowl_metrics["total_wickets"] = (
    bowl_metrics["pressure_wickets"]
    + bowl_metrics["normal_wickets"]
)

bowl_metrics["total_economy"] = np.where(
    bowl_metrics["total_bowler_balls"] > 0,
    bowl_metrics["total_bowler_runs"] * 6
    / bowl_metrics["total_bowler_balls"],
    0
)

# ------------------------------------------------------------
# STEP 14: MINIMUM SAMPLE FILTER
# ------------------------------------------------------------

bat_metrics["eligible_for_ranking"] = (
    bat_metrics["pressure_balls"] >= 30
).astype(int)

bowl_metrics["eligible_for_ranking"] = (
    bowl_metrics["pressure_bowler_balls"] >= 30
).astype(int)

# ------------------------------------------------------------
# STEP 15: SAVE OUTPUTS
# ------------------------------------------------------------

BATTER_OUTPUT = OUTPUT_PATH / "batter_metrics.csv"
BOWLER_OUTPUT = OUTPUT_PATH / "bowler_metrics.csv"

bat_metrics.to_csv(BATTER_OUTPUT, index=False)
bowl_metrics.to_csv(BOWLER_OUTPUT, index=False)

# ------------------------------------------------------------
# STEP 16: SUMMARY
# ------------------------------------------------------------

print("\nPLAYER METRICS SUMMARY")

print("Total batters:", len(bat_metrics))
print("Eligible batters:", bat_metrics["eligible_for_ranking"].sum())

print("Total bowlers:", len(bowl_metrics))
print("Eligible bowlers:", bowl_metrics["eligible_for_ranking"].sum())

print("\nPRESSURE ECONOMY CHECK")
print(
    bowl_metrics[
        bowl_metrics["eligible_for_ranking"] == 1
    ]["pressure_economy"].describe()
)

print("\nNORMAL ECONOMY CHECK")
print(
    bowl_metrics[
        bowl_metrics["eligible_for_ranking"] == 1
    ]["normal_economy"].describe()
)

print("\nSaved batter metrics:", BATTER_OUTPUT)
print("Saved bowler metrics:", BOWLER_OUTPUT)

print("\nPlayer metrics completed!")
