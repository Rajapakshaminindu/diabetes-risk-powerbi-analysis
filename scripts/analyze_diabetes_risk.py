"""CLI utility for validating, cleaning, and summarizing the diabetes risk dataset.

Replicates the Power Query data-cleaning and WHO BMI categorization logic in
pure Python so cohort metrics can be verified reproducibly from the command line.
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path
from typing import Any

DEFAULT_INPUT = Path(__file__).resolve().parent.parent / "data" / "diabetes_risk.csv"
IMPUTE_COLUMNS = ("smoking_status", "alcohol_consumption", "income_bracket")
RISK_LEVELS = ("Low", "Moderate", "High")
BMI_CATEGORIES = ("Underweight", "Normal", "Overweight", "Obese")


def classify_bmi(bmi: float) -> str:
    """Return the WHO BMI category matching the Power Query M conditional logic."""
    if bmi <= 18.5:
        return "Underweight"
    if bmi <= 24.9:
        return "Normal"
    if bmi <= 29.9:
        return "Overweight"
    return "Obese"


def load_and_clean_records(
    csv_path: Path, city: str | None = None
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Load CSV rows, impute missing categorical fields, and add bmi_category.

    Returns the cleaned rows (optionally filtered by city) and a count of
    imputed values per column across the loaded dataset before city filtering.
    """
    missing_counts: dict[str, int] = {col: 0 for col in IMPUTE_COLUMNS}
    cleaned_rows: list[dict[str, Any]] = []

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for raw_row in reader:
            row: dict[str, Any] = dict(raw_row)
            for col in IMPUTE_COLUMNS:
                if not row.get(col, "").strip():
                    missing_counts[col] += 1
                    row[col] = "Unknown"

            row["age_num"] = int(row["age"])
            row["bmi_num"] = float(row["bmi"])
            row["bmi_category"] = classify_bmi(row["bmi_num"])

            if city is None or row["city"].lower() == city.lower():
                cleaned_rows.append(row)

    return cleaned_rows, missing_counts


def summarize_cohort(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute core demographic, BMI, activity, and diabetes risk metrics."""
    total = len(rows)
    if total == 0:
        raise ValueError("No matching patient records found for summary.")

    avg_age = sum(r["age_num"] for r in rows) / total
    avg_bmi = sum(r["bmi_num"] for r in rows) / total
    bmi_counts = Counter(r["bmi_category"] for r in rows)
    risk_counts = Counter(r["diabetes_risk"] for r in rows)
    city_counts = Counter(r["city"] for r in rows)
    activity_risk = Counter(
        (r["physical_activity_level"], r["diabetes_risk"]) for r in rows
    )

    return {
        "total_patients": total,
        "average_age": round(avg_age, 2),
        "average_bmi": round(avg_bmi, 2),
        "bmi_counts": {cat: bmi_counts.get(cat, 0) for cat in BMI_CATEGORIES},
        "risk_counts": {lvl: risk_counts.get(lvl, 0) for lvl in RISK_LEVELS},
        "city_count": len(city_counts),
        "top_cities": city_counts.most_common(5),
        "activity_risk": activity_risk,
    }


def export_cleaned_csv(rows: list[dict[str, Any]], output_path: Path) -> None:
    """Write cleaned records (including bmi_category) to a CSV file."""
    if not rows:
        raise ValueError("Cannot export an empty dataset.")

    fieldnames = [k for k in rows[0].keys() if k not in ("age_num", "bmi_num")]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in fieldnames})


def format_report(
    summary: dict[str, Any],
    missing_counts: dict[str, int],
    city: str | None = None,
) -> str:
    """Format a readable plain-text summary report."""
    total = summary["total_patients"]
    scope = f"City: {city}" if city else f"All Cities ({summary['city_count']} cities)"
    lines = [
        f"=== Diabetes Risk Cohort Summary ({scope}) ===",
        f"Total Patients : {total:,}",
        f"Average Age    : {summary['average_age']:.2f} years",
        f"Average BMI    : {summary['average_bmi']:.2f} kg/m^2",
        "",
        "BMI Category Breakdown:",
    ]
    for cat in BMI_CATEGORIES:
        count = summary["bmi_counts"][cat]
        pct = (count / total) * 100
        lines.append(f"  - {cat:<11}: {count:>6,} ({pct:5.2f}%)")

    lines.append("")
    lines.append("Diabetes Risk Distribution:")
    for lvl in RISK_LEVELS:
        count = summary["risk_counts"][lvl]
        pct = (count / total) * 100
        lines.append(f"  - {lvl:<11}: {count:>6,} ({pct:5.2f}%)")

    lines.append("")
    lines.append("Physical Activity vs. High Diabetes Risk:")
    for level in ("Sedentary", "Moderate", "Active"):
        group_total = sum(
            summary["activity_risk"].get((level, r), 0) for r in RISK_LEVELS
        )
        high_count = summary["activity_risk"].get((level, "High"), 0)
        high_pct = (high_count / group_total * 100) if group_total else 0.0
        lines.append(
            f"  - {level:<11}: {high_count:>5,} / {group_total:<5,} High Risk ({high_pct:5.2f}%)"
        )

    lines.append("")
    lines.append("Imputed Missing Values (Full Dataset -> 'Unknown'):")
    for col, count in missing_counts.items():
        lines.append(f"  - {col:<20}: {count:,}")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate, clean, and summarize the diabetes risk dataset."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help="Path to the raw diabetes_risk.csv file.",
    )
    parser.add_argument(
        "--city",
        type=str,
        default=None,
        help="Optional city name filter (e.g. Bengaluru).",
    )
    parser.add_argument(
        "--export-clean",
        type=Path,
        default=None,
        help="Optional output path to save the cleaned CSV with bmi_category.",
    )
    args = parser.parse_args()

    rows, missing_counts = load_and_clean_records(args.input, city=args.city)
    summary = summarize_cohort(rows)
    print(format_report(summary, missing_counts, city=args.city))

    if args.export_clean is not None:
        export_cleaned_csv(rows, args.export_clean)
        print(f"\nExported cleaned dataset ({len(rows):,} rows) to: {args.export_clean}")


if __name__ == "__main__":
    main()
