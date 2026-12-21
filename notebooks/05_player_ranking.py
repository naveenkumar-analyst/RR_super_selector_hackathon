
# ============================================================
# RR SUPER SELECTOR
# FILE: 05_player_ranking.py
# PURPOSE: Rank top 10 batters and bowlers under pressure
# ============================================================

import pandas as pd
import numpy as np
from pathlib import Path

# ------------------------------------------------------------
# STEP 1: PATHS
# ------------------------------------------------------------

PROJECT_PATH = Path(__file__).resolve().parent.parent
OUTPUT_PATH = PROJECT_PATH / "outputs"

BATTER_FILE = OUTPUT_PATH / "batter_metrics.csv"
BOWLER_FILE = OUTPUT_PATH / "bowler_metrics.csv"

# ------------------------------------------------------------
# STEP 2: LOAD DATA
# ------------------------------------------------------------

bat = pd.read_csv(BATTER_FILE)
bowl = pd.read_csv(BOWLER_FILE)

print("Batters loaded:", len(bat))
print("Bowlers loaded:", len(bowl))

# ------------------------------------------------------------
# STEP 3: BATTER FILTER
# ------------------------------------------------------------

bat = bat[
    bat["eligible_for_ranking"] == 1
].copy()

# ------------------------------------------------------------
# STEP 4: BATTER PERFORMANCE DIFFERENCE
# ------------------------------------------------------------

bat["strike_rate_difference"] = (
    bat["pressure_strike_rate"]
    - bat["normal_strike_rate"]
)

# Pressure contribution percentage
bat["pressure_run_percentage"] = np.where(
    bat["total_runs"] > 0,
    bat["pressure_runs"] * 100
    / bat["total_runs"],
    0
)

# ------------------------------------------------------------
# STEP 5: BATTER RANKING SCORE
# ------------------------------------------------------------

# Higher pressure strike rate is better
# Higher pressure runs add reliability
# Positive pressure-vs-normal difference adds value

bat["batter_score"] = (
    bat["pressure_strike_rate"] * 0.50
    + bat["pressure_runs"] * 0.20
    + bat["strike_rate_difference"] * 0.20
    + bat["pressure_matches"] * 0.10
)

# ------------------------------------------------------------
# STEP 6: BATTER RANKING
# ------------------------------------------------------------

bat = bat.sort_values(
    "batter_score",
    ascending=False
).reset_index(drop=True)

bat["batter_rank"] = (
    bat.index + 1
)

top10_batters = bat.head(10).copy()

# ------------------------------------------------------------
# STEP 7: BOWLER FILTER
# ------------------------------------------------------------

bowl = bowl[
    bowl["eligible_for_ranking"] == 1
].copy()

# ------------------------------------------------------------
# STEP 8: BOWLER PERFORMANCE DIFFERENCE
# ------------------------------------------------------------

bowl["economy_difference"] = (
    bowl["normal_economy"]
    - bowl["pressure_economy"]
)

# ------------------------------------------------------------
# STEP 9: BOWLER RANKING SCORE
# ------------------------------------------------------------

# Lower pressure economy is better
# More pressure wickets are better
# More wickets per 100 balls are better

bowl["bowler_score"] = (
    bowl["pressure_wickets_per_100_balls"] * 0.40
    + bowl["pressure_wickets"] * 0.30
    + bowl["economy_difference"] * 0.20
    + bowl["pressure_bowler_matches"] * 0.10
)

# ------------------------------------------------------------
# STEP 10: BOWLER RANKING
# ------------------------------------------------------------

bowl = bowl.sort_values(
    "bowler_score",
    ascending=False
).reset_index(drop=True)

bowl["bowler_rank"] = (
    bowl.index + 1
)

top10_bowlers = bowl.head(10).copy()

# ------------------------------------------------------------
# STEP 11: SAVE RANKINGS
# ------------------------------------------------------------

BATTER_RANKING_FILE = (
    OUTPUT_PATH / "batter_rankings.csv"
)

BOWLER_RANKING_FILE = (
    OUTPUT_PATH / "bowler_rankings.csv"
)

TOP10_BATTER_FILE = (
    OUTPUT_PATH / "top10_batters.csv"
)

TOP10_BOWLER_FILE = (
    OUTPUT_PATH / "top10_bowlers.csv"
)

bat.to_csv(
    BATTER_RANKING_FILE,
    index=False
)

bowl.to_csv(
    BOWLER_RANKING_FILE,
    index=False
)

top10_batters.to_csv(
    TOP10_BATTER_FILE,
    index=False
)

top10_bowlers.to_csv(
    TOP10_BOWLER_FILE,
    index=False
)

# ------------------------------------------------------------
# STEP 12: DISPLAY TOP 10
# ------------------------------------------------------------

print("\n================ TOP 10 BATTERS ================")

print(
    top10_batters[
        [
            "batter_rank",
            "striker_name",
            "pressure_runs",
            "pressure_balls",
            "pressure_strike_rate",
            "normal_strike_rate",
            "batter_score"
        ]
    ].to_string(index=False)
)

print("\n================ TOP 10 BOWLERS ================")

print(
    top10_bowlers[
        [
            "bowler_rank",
            "bowler_name",
            "pressure_wickets",
            "pressure_bowler_balls",
            "pressure_economy",
            "normal_economy",
            "bowler_score"
        ]
    ].to_string(index=False)
)

print("\nRanking completed successfully!")
