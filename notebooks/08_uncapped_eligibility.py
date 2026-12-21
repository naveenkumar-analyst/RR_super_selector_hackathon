
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
OUT = BASE_DIR / "outputs"

# Input files
uncapped_file = OUT / "ipl_2025_actual_uncapped_players.csv"
batter_file = OUT / "batter_rankings.csv"
bowler_file = OUT / "bowler_rankings.csv"

# Output files
top_batters_file = OUT / "top10_uncapped_batters.csv"
top_bowlers_file = OUT / "top10_uncapped_bowlers.csv"

# Load datasets
uncapped = pd.read_csv(uncapped_file)
batters = pd.read_csv(batter_file)
bowlers = pd.read_csv(bowler_file)

# -------------------------
# TOP 10 UNCAPPED BATTERS
# -------------------------

uncapped_batters = uncapped[
    uncapped["role"] == "Batter"
].drop_duplicates(subset=["player_id"])

batters_joined = uncapped_batters.merge(
    batters,
    left_on="player_id",
    right_on="striker_id",
    how="inner"
)

# Only eligible ranked players
batters_joined = batters_joined[
    batters_joined["eligible_for_ranking"] == True
]

top10_batters = batters_joined.sort_values(
    "batter_score",
    ascending=False
).head(10)

top10_batters.to_csv(top_batters_file, index=False)

# -------------------------
# TOP 10 UNCAPPED BOWLERS
# -------------------------

uncapped_bowlers = uncapped[
    uncapped["role"] == "Bowler"
].drop_duplicates(subset=["player_id"])

bowlers_joined = uncapped_bowlers.merge(
    bowlers,
    left_on="player_id",
    right_on="bowler_id",
    how="inner"
)

# Only eligible ranked players
bowlers_joined = bowlers_joined[
    bowlers_joined["eligible_for_ranking"] == True
]

top10_bowlers = bowlers_joined.sort_values(
    "bowler_score",
    ascending=False
).head(10)

top10_bowlers.to_csv(top_bowlers_file, index=False)

# -------------------------
# SUMMARY
# -------------------------

print("\nUNCAPPED RANKING COMPLETED!")

print("\nTop 10 Uncapped Batters:")
print(
    top10_batters[
        ["player_name", "pressure_runs", "pressure_strike_rate", "batter_score"]
    ].to_string(index=False)
)

print("\nTop 10 Uncapped Bowlers:")
print(
    top10_bowlers[
        ["player_name", "pressure_wickets", "pressure_economy", "bowler_score"]
    ].to_string(index=False)
)

print("\nFiles saved:")
print(top_batters_file)
print(top_bowlers_file)
