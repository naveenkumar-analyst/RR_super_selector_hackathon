
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule

# ============================================================
# RR SupeRR Selector - Step 07: Excel Export
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_FILE = OUTPUT_DIR / "RR_SupeRR_Selector_Analysis.xlsx"

# CSV -> Excel sheet mapping
SHEETS = {
    "top10_batters.csv": "Top10_Batters",
    "top10_bowlers.csv": "Top10_Bowlers",
    "batter_rankings.csv": "All_Batter_Rankings",
    "bowler_rankings.csv": "All_Bowler_Rankings",
    "batter_metrics.csv": "Batter_Metrics",
    "bowler_metrics.csv": "Bowler_Metrics",
    "validation_report.csv": "Validation",
}

# ============================================================
# 1. CREATE EXCEL WORKBOOK
# ============================================================

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:

    for csv_file, sheet_name in SHEETS.items():

        csv_path = OUTPUT_DIR / csv_file

        if not csv_path.exists():
            print(f"[SKIP] Missing file: {csv_file}")
            continue

        df = pd.read_csv(csv_path, low_memory=False)

        df.to_excel(
            writer,
            sheet_name=sheet_name,
            index=False
        )

        print(f"[DONE] {sheet_name} | {len(df)} rows")

# ============================================================
# 2. FORMAT WORKBOOK
# ============================================================

wb = load_workbook(OUTPUT_FILE)

header_fill = PatternFill(
    fill_type="solid",
    fgColor="17365D"
)

header_font = Font(
    bold=True,
    color="FFFFFF",
    size=11
)

for ws in wb.worksheets:

    # Header formatting
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    for cell in ws[1]:

        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    ws.row_dimensions[1].height = 25

    # Column width adjustment
    for column_cells in ws.columns:

        max_length = 0
        column_letter = get_column_letter(
            column_cells[0].column
        )

        for cell in column_cells[:3000]:

            if cell.value is not None:
                max_length = max(
                    max_length,
                    len(str(cell.value))
                )

        ws.column_dimensions[column_letter].width = min(
            max(max_length + 2, 12),
            30
        )

    # Top 10 ranking visual formatting
    if ws.title in ["Top10_Batters", "Top10_Bowlers"]:

        ws.sheet_view.showGridLines = False

        for row in ws.iter_rows(min_row=2):

            for cell in row:
                cell.alignment = Alignment(vertical="center")

# ============================================================
# 3. ADD WORKBOOK TITLE TO PROPERTIES
# ============================================================

wb.properties.title = "RR SupeRR Selector Player Analysis"
wb.properties.subject = "Pressure Performance Player Rankings"
wb.properties.creator = "RR SupeRR Selector"

# ============================================================
# 4. SAVE FINAL WORKBOOK
# ============================================================

wb.save(OUTPUT_FILE)

print("\n" + "=" * 60)
print("EXCEL EXPORT COMPLETED")
print("=" * 60)

print(f"\nWorkbook created:\n{OUTPUT_FILE}")

print("\nAvailable sheets:")

for ws in wb.worksheets:
    print(f"- {ws.title}")

print("\nExcel workbook ready for Power BI!")
