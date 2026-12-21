
from pathlib import Path
import pandas as pd

# ============================================================
# RR SupeRR Selector - Step 06: Validation
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

checks = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    checks.append((name, status, detail))
    print(f"[{status}] {name} | {detail}")


def warn(name, detail):
    checks.append((name, "WARN", detail))
    print(f"[WARN] {name} | {detail}")


def load_csv(filename):
    path = OUTPUT_DIR / filename

    if not path.exists():
        check(f"File exists: {filename}", False, "File missing")
        return None

    df = pd.read_csv(path, low_memory=False)
    check(f"File exists: {filename}", True, f"{len(df)} rows")
    return df


print("\n" + "=" * 60)
print("RR SupeRR SELECTOR - STEP 06 VALIDATION")
print("=" * 60)

# ------------------------------------------------------------
# 1. INPUT FILE VALIDATION
# ------------------------------------------------------------

required_inputs = [
    "matches.csv",
    "ball_by_ball.csv",
    "teams.csv",
    "playing_eleven.csv",
]

for filename in required_inputs:
    exists = (DATA_DIR / filename).exists()

    check(
        f"Input file: {filename}",
        exists,
        "Available" if exists else "Missing"
    )

# ------------------------------------------------------------
# 2. LOAD OUTPUT FILES
# ------------------------------------------------------------

pressure = load_csv("pressure_deliveries.csv")
batter_metrics = load_csv("batter_metrics.csv")
bowler_metrics = load_csv("bowler_metrics.csv")
batter_rankings = load_csv("batter_rankings.csv")
bowler_rankings = load_csv("bowler_rankings.csv")
top10_batters = load_csv("top10_batters.csv")
top10_bowlers = load_csv("top10_bowlers.csv")

# ------------------------------------------------------------
# 3. PRESSURE DATA VALIDATION
# ------------------------------------------------------------

if pressure is not None:

    check(
        "Pressure dataset row count",
        len(pressure) == 194014,
        f"Actual rows: {len(pressure)}"
    )

    # Pressure flag
    if "pressure_flag" in pressure.columns:

        valid_values = pressure["pressure_flag"].dropna().isin([0, 1]).all()

        check(
            "Pressure flag binary",
            valid_values,
            "Only 0 and 1 expected"
        )

        pressure_count = pressure["pressure_flag"].sum()

        check(
            "Pressure delivery count",
            pressure_count == 79521,
            f"Actual: {int(pressure_count)}"
        )

    else:
        check("Pressure flag column", False, "Missing pressure_flag")

    # Legal ball flag
    if "is_legal_ball" in pressure.columns:

        legal_values = pressure["is_legal_ball"].dropna().isin(
            [0, 1, True, False]
        ).all()

        check(
            "Legal ball flag binary",
            legal_values,
            "Only 0 and 1 expected"
        )

        legal_count = pressure["is_legal_ball"].sum()

        check(
            "Legal delivery count",
            legal_count == 185975,
            f"Actual: {int(legal_count)}"
        )

    else:
        check("Legal ball column", False, "Missing is_legal_ball")

# ------------------------------------------------------------
# 4. CHASE TARGET AND RRR VALIDATION
# ------------------------------------------------------------

if pressure is not None:

    if "innings" in pressure.columns:

        second_innings = pressure[pressure["innings"] == 2]

        check(
            "Second innings records",
            len(second_innings) > 0,
            f"Rows: {len(second_innings)}"
        )

        # Actual target column is target
        if "target" in pressure.columns:

            missing_targets = second_innings["target"].isna().sum()

            check(
                "Second innings target availability",
                missing_targets == 0,
                f"Missing targets: {missing_targets}"
            )

        else:
            check("Target column", False, "Missing target")

        # Required run rate
        if "required_run_rate" in pressure.columns:

            missing_rrr = second_innings["required_run_rate"].isna().sum()

            check(
                "Second innings RRR availability",
                missing_rrr == 0,
                f"Missing RRR: {missing_rrr}"
            )

        else:
            check("required_run_rate column", False, "Missing required_run_rate")

    else:
        check("innings column", False, "Missing innings")

# ------------------------------------------------------------
# 5. BATTER METRICS VALIDATION
# ------------------------------------------------------------

if batter_metrics is not None:

    check(
        "Batter metrics not empty",
        len(batter_metrics) > 0,
        f"Rows: {len(batter_metrics)}"
    )

    if "pressure_balls" in batter_metrics.columns:

        # All batters need not have pressure balls.
        # Eligible players must have at least 30.
        eligible_batters = batter_metrics[
            batter_metrics["pressure_balls"] >= 30
        ]

        check(
            "Batter eligibility",
            len(eligible_batters) == 397,
            f"Eligible batters: {len(eligible_batters)}"
        )

        zero_pressure = (
            batter_metrics["pressure_balls"] == 0
        ).sum()

        warn(
            "Batters without pressure deliveries",
            f"{zero_pressure} players have zero pressure balls"
        )

    if "pressure_strike_rate" in batter_metrics.columns:

        missing_sr = batter_metrics["pressure_strike_rate"].isna().sum()

        check(
            "Batter pressure strike rate available",
            missing_sr == 0,
            f"Missing values: {missing_sr}"
        )

# ------------------------------------------------------------
# 6. BOWLER METRICS VALIDATION
# ------------------------------------------------------------

if bowler_metrics is not None:

    check(
        "Bowler metrics not empty",
        len(bowler_metrics) > 0,
        f"Rows: {len(bowler_metrics)}"
    )

    if "pressure_balls" in bowler_metrics.columns:

        eligible_bowlers = bowler_metrics[
            bowler_metrics["pressure_balls"] >= 30
        ]

        check(
            "Bowler eligibility",
            len(eligible_bowlers) == 334,
            f"Eligible bowlers: {len(eligible_bowlers)}"
        )

    if "pressure_economy" in bowler_metrics.columns:

        missing_economy = bowler_metrics["pressure_economy"].isna().sum()

        check(
            "Bowler pressure economy available",
            missing_economy == 0,
            f"Missing values: {missing_economy}"
        )

    if "normal_economy" in bowler_metrics.columns:

        zero_economy = (
            bowler_metrics["normal_economy"] == 0
        ).sum()

        if zero_economy > 0:

            warn(
                "Normal economy zero values",
                f"{zero_economy} bowlers have zero normal economy"
            )

# ------------------------------------------------------------
# 7. TOP 10 RANKING VALIDATION
# ------------------------------------------------------------

def validate_top10(df, role):

    if df is None:
        return

    check(
        f"{role} Top 10 row count",
        len(df) == 10,
        f"Actual rows: {len(df)}"
    )

    id_column = "striker_id" if role == "Batter" else "bowler_id"

    if id_column in df.columns:

        duplicates = df[id_column].duplicated().sum()

        check(
            f"{role} Top 10 unique players",
            duplicates == 0,
            f"Duplicates: {duplicates}"
        )

    if "rank" in df.columns:

        expected = list(range(1, len(df) + 1))

        check(
            f"{role} ranking sequence",
            df["rank"].tolist() == expected,
            f"Ranks: {df['rank'].tolist()}"
        )

    if "ranking_score" in df.columns:

        sorted_scores = df["ranking_score"].is_monotonic_decreasing

        check(
            f"{role} ranking score order",
            sorted_scores,
            "Scores descending"
        )


validate_top10(top10_batters, "Batter")
validate_top10(top10_bowlers, "Bowler")

# ------------------------------------------------------------
# 8. FULL RANKING VALIDATION
# ------------------------------------------------------------

if batter_rankings is not None and "ranking_score" in batter_rankings.columns:

    check(
        "Batter full ranking score order",
        batter_rankings["ranking_score"].is_monotonic_decreasing,
        "Scores descending"
    )

if bowler_rankings is not None and "ranking_score" in bowler_rankings.columns:

    check(
        "Bowler full ranking score order",
        bowler_rankings["ranking_score"].is_monotonic_decreasing,
        "Scores descending"
    )

# ------------------------------------------------------------
# 9. FINAL VALIDATION SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("VALIDATION SUMMARY")
print("=" * 60)

summary = pd.DataFrame(
    checks,
    columns=["Check", "Status", "Details"]
)

print(summary.to_string(index=False))

passed = (summary["Status"] == "PASS").sum()
warnings = (summary["Status"] == "WARN").sum()
failed = (summary["Status"] == "FAIL").sum()

print("\nTotal checks :", len(summary))
print("PASS         :", passed)
print("WARN         :", warnings)
print("FAIL         :", failed)

if failed == 0 and warnings == 0:
    print("\nALL VALIDATION CHECKS PASSED!")

elif failed == 0:
    print("\nVALIDATION COMPLETED WITH WARNINGS.")

else:
    print("\nVALIDATION FAILED. Fix failed checks before proceeding.")

# ------------------------------------------------------------
# 10. SAVE VALIDATION REPORT
# ------------------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

report_path = OUTPUT_DIR / "validation_report.csv"

summary.to_csv(report_path, index=False)

print(f"\nValidation report saved: {report_path}")
