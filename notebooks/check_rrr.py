
import pandas as pd

matches = pd.read_csv("data/matches.csv")

print("MATCH COLUMNS:")
print(matches.columns.tolist())

print("\nREVISED TARGET SAMPLE:")
cols = [
    c for c in matches.columns
    if "target" in c.lower() or "revised" in c.lower()
]

print(matches[cols].head(10).to_string())

print("\nREVISED TARGET NON-NULL COUNTS:")
print(matches[cols].notna().sum())
