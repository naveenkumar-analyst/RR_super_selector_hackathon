
# ============================================================
# RR SUPER SELECTOR
# FILE: 03_pressure_detection.py
# PURPOSE: Correct delivery calculations + pressure detection
# ============================================================

import pandas as pd
import numpy as np
from pathlib import Path

# ------------------------------------------------------------
# STEP 1: PATHS
# ------------------------------------------------------------

PROJECT_PATH = Path(__file__).resolve().parent.parent
OUTPUT_PATH = PROJECT_PATH / "outputs"

BALL_FILE = OUTPUT_PATH / "eligible_ball_by_ball.csv"
MATCH_FILE = OUTPUT_PATH / "eligible_matches.csv"

# ------------------------------------------------------------
# STEP 2: LOAD DATA
# ------------------------------------------------------------

ball = pd.read_csv(BALL_FILE)
matches = pd.read_csv(MATCH_FILE)

print("Ball records:", len(ball))
print("Matches:", len(matches))

# ------------------------------------------------------------
# STEP 3: SORT DATA
# ------------------------------------------------------------

ball = ball.sort_values(
    ["match_id", "innings", "overid", "over_ball_num"]
).reset_index(drop=True)

# ------------------------------------------------------------
# STEP 4: MERGE MATCH DATA
# ------------------------------------------------------------

match_columns = [
    "match_id",
    "match_date",
    "comp_name",
    "match_format",
    "season",
    "first_inn_revised_overs",
    "second_inn_revised_overs",
    "revised_target"
]

available_columns = [
    col for col in match_columns
    if col in matches.columns
]

ball = ball.merge(
    matches[available_columns],
    on="match_id",
    how="left",
    validate="many_to_one"
)

# ------------------------------------------------------------
# STEP 5: NUMERIC CONVERSION
# ------------------------------------------------------------

ball["runs"] = pd.to_numeric(
    ball["runs"], errors="coerce"
).fillna(0)

ball["extras_2_runs"] = pd.to_numeric(
    ball["extras_2_runs"], errors="coerce"
).fillna(0)

ball["is_wicket"] = (
    ball["is_wicket"]
    .fillna(False)
    .astype(bool)
    .astype(int)
)

# ------------------------------------------------------------
# STEP 6: BATTER RUNS
# ------------------------------------------------------------

ball["batter_runs"] = ball["runs"]

# ------------------------------------------------------------
# STEP 7: LEGAL DELIVERY IDENTIFICATION
# ------------------------------------------------------------

# Wide and Overstep are illegal deliveries
ball["is_legal_ball"] = (
    ~ball["extras_type"].isin(["wide", "Overstep"])
).astype(int)

# ------------------------------------------------------------
# STEP 8: TEAM RUNS ESTIMATE
# ------------------------------------------------------------

# Wide / Overstep automatic penalty = 1 run
ball["automatic_extra_runs"] = np.where(
    ball["extras_type"].isin(["wide", "Overstep"]),
    1,
    0
)

ball["team_runs"] = (
    ball["batter_runs"]
    + ball["automatic_extra_runs"]
    + ball["extras_2_runs"]
)

# ------------------------------------------------------------
# STEP 9: INNINGS TOTALS BEFORE DELIVERY
# ------------------------------------------------------------

group_columns = ["match_id", "innings"]

ball["innings_runs_before"] = (
    ball.groupby(group_columns)["team_runs"].cumsum()
    - ball["team_runs"]
)

ball["legal_balls_before"] = (
    ball.groupby(group_columns)["is_legal_ball"].cumsum()
    - ball["is_legal_ball"]
)

ball["wickets_before"] = (
    ball.groupby(group_columns)["is_wicket"].cumsum()
    - ball["is_wicket"]
)

# ------------------------------------------------------------
# STEP 10: OVER AND INNINGS STAGE
# ------------------------------------------------------------

ball["over_number"] = ball["overid"]

ball["is_powerplay"] = (
    ball["over_number"].between(1, 6)
).astype(int)

ball["is_middle_over"] = (
    ball["over_number"].between(7, 15)
).astype(int)

ball["is_death_over"] = (
    ball["over_number"].between(16, 20)
).astype(int)

# ------------------------------------------------------------
# STEP 11: FIRST INNINGS SCORE + TARGET
# ------------------------------------------------------------

# First innings final score for each match
first_innings_scores = (
    ball[ball["innings"] == 1]
    .groupby("match_id")["team_runs"]
    .sum()
    .rename("first_innings_score")
)

ball = ball.merge(
    first_innings_scores,
    on="match_id",
    how="left",
    validate="many_to_one"
)

# Normal target = first innings score + 1
ball["normal_target"] = (
    ball["first_innings_score"] + 1
)

# Revised target available only for revised matches
ball["target"] = np.nan

second_innings = ball["innings"] == 2

ball.loc[second_innings, "target"] = (
    ball.loc[second_innings, "revised_target"]
    .fillna(
        ball.loc[second_innings, "normal_target"]
    )
)

# ------------------------------------------------------------
# STEP 12: RUNS REQUIRED
# ------------------------------------------------------------

ball["runs_required"] = (
    ball["target"] - ball["innings_runs_before"]
)

ball["runs_required"] = (
    ball["runs_required"].clip(lower=0)
)

# ------------------------------------------------------------
# STEP 13: BALLS REMAINING
# ------------------------------------------------------------

ball["innings_overs"] = np.where(
    ball["innings"] == 1,
    ball["first_inn_revised_overs"],
    ball["second_inn_revised_overs"]
)

ball["innings_overs"] = (
    ball["innings_overs"].fillna(20)
)

ball["total_legal_balls"] = (
    ball["innings_overs"] * 6
)

ball["balls_remaining"] = (
    ball["total_legal_balls"]
    - ball["legal_balls_before"]
)

ball["balls_remaining"] = (
    ball["balls_remaining"].clip(lower=1)
)

# ------------------------------------------------------------
# STEP 14: REQUIRED RUN RATE
# ------------------------------------------------------------

ball["required_run_rate"] = np.where(
    second_innings,
    ball["runs_required"] * 6
    / ball["balls_remaining"],
    np.nan
)

# ------------------------------------------------------------
# STEP 15: PRESSURE INDICATORS
# ------------------------------------------------------------

# High RRR pressure >= 10 runs per over
ball["high_rrr_pressure"] = (
    ball["required_run_rate"] >= 10
).fillna(False).astype(int)

# Wicket pressure: 5 or more wickets lost
ball["wicket_pressure"] = (
    ball["wickets_before"] >= 5
).astype(int)

# Death-over pressure
ball["death_pressure"] = (
    ball["is_death_over"]
)

# ------------------------------------------------------------
# STEP 16: COMBINED PRESSURE FLAG
# ------------------------------------------------------------

ball["pressure_flag"] = (
    (ball["death_pressure"] == 1)
    | (ball["wicket_pressure"] == 1)
    | (ball["high_rrr_pressure"] == 1)
).astype(int)

# ------------------------------------------------------------
# STEP 17: SAVE OUTPUT
# ------------------------------------------------------------

OUTPUT_FILE = OUTPUT_PATH / "pressure_deliveries.csv"

ball.to_csv(
    OUTPUT_FILE,
    index=False
)

# ------------------------------------------------------------
# STEP 18: SUMMARY
# ------------------------------------------------------------

print("\nPRESSURE DETECTION SUMMARY")

print("Total deliveries:", len(ball))
print("Legal deliveries:", ball["is_legal_ball"].sum())
print("Pressure deliveries:", ball["pressure_flag"].sum())
print("Death-over deliveries:", ball["death_pressure"].sum())
print("Wicket-pressure deliveries:", ball["wicket_pressure"].sum())
print("High-RRR deliveries:", ball["high_rrr_pressure"].sum())

print(
    "Second innings deliveries:",
    second_innings.sum()
)

print(
    "Second innings with target:",
    ball.loc[second_innings, "target"].notna().sum()
)

print(
    "Second innings with RRR:",
    ball.loc[second_innings, "required_run_rate"].notna().sum()
)

print("\nSaved:", OUTPUT_FILE)
print("\nPressure detection completed!")
