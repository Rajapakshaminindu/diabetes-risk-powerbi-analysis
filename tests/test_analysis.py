"""Unit tests for the diabetes risk data-cleaning and aggregation utilities."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from analyze_diabetes_risk import (  # noqa: E402
    classify_bmi,
    export_cleaned_csv,
    load_and_clean_records,
    summarize_cohort,
)

DATASET_PATH = Path(__file__).resolve().parent.parent / "data" / "diabetes_risk.csv"


class TestDiabetesRiskAnalysis(unittest.TestCase):
    def test_classify_bmi_boundaries(self) -> None:
        self.assertEqual(classify_bmi(18.5), "Underweight")
        self.assertEqual(classify_bmi(18.6), "Normal")
        self.assertEqual(classify_bmi(24.9), "Normal")
        self.assertEqual(classify_bmi(25.0), "Overweight")
        self.assertEqual(classify_bmi(29.9), "Overweight")
        self.assertEqual(classify_bmi(30.0), "Obese")

    def test_full_dataset_totals_and_imputation(self) -> None:
        rows, missing = load_and_clean_records(DATASET_PATH)
        self.assertEqual(len(rows), 15000)
        self.assertEqual(missing["smoking_status"], 472)
        self.assertEqual(missing["alcohol_consumption"], 3788)
        self.assertEqual(missing["income_bracket"], 463)
        self.assertTrue(all(r["smoking_status"] != "" for r in rows))
        self.assertTrue(all(r["alcohol_consumption"] != "" for r in rows))
        self.assertTrue(all(r["income_bracket"] != "" for r in rows))

        summary = summarize_cohort(rows)
        self.assertEqual(summary["total_patients"], 15000)
        self.assertEqual(summary["city_count"], 18)

    def test_bengaluru_filter_matches_dashboard_preview(self) -> None:
        rows, _ = load_and_clean_records(DATASET_PATH, city="Bengaluru")
        summary = summarize_cohort(rows)
        self.assertEqual(summary["total_patients"], 1535)
        self.assertEqual(summary["average_age"], 44.48)
        self.assertEqual(summary["average_bmi"], 22.97)
        self.assertEqual(
            summary["bmi_counts"],
            {"Normal": 888, "Overweight": 360, "Underweight": 203, "Obese": 84},
        )

    def test_export_cleaned_csv(self) -> None:
        rows, _ = load_and_clean_records(DATASET_PATH, city="Bengaluru")
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "cleaned.csv"
            export_cleaned_csv(rows, out_path)
            content = out_path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(content), 1536)  # header + 1535 rows
            self.assertIn("bmi_category", content[0].split(","))


if __name__ == "__main__":
    unittest.main()
