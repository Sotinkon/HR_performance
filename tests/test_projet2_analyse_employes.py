import contextlib
import csv
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from projet2_analyse_employes import (
    calculate_contribution_score,
    generate_demo_data,
    load_employee_data,
    parse_args,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "projet2_analyse_employes.py"


class EmployeeAnalysisTests(unittest.TestCase):
    def test_demo_data_is_reproducible_and_has_expected_size(self):
        first = generate_demo_data()
        second = generate_demo_data()

        pd.testing.assert_frame_equal(first, second)
        self.assertEqual(len(first), 200)

    def test_loader_discards_invalid_rows_and_requires_unique_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "employees.csv"
            pd.DataFrame(
                [
                    ["1", " Sales ", "80", "40", "75"],
                    ["2", "IT", "not-a-number", "40", "70"],
                    ["3", "HR", "70", "0", "60"],
                ],
                columns=[
                    "EmployeeID",
                    "Department",
                    "PerformanceScore",
                    "HoursWorked",
                    "Satisfaction",
                ],
            ).to_csv(path, index=False)

            loaded = load_employee_data(path)

            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded.loc[0, "Department"], "Sales")

            duplicate_path = Path(directory) / "duplicates.csv"
            pd.DataFrame(
                [
                    ["1", "Sales", 80, 40, 75],
                    ["1", "IT", 70, 38, 70],
                ],
                columns=loaded.columns,
            ).to_csv(duplicate_path, index=False)
            with self.assertRaisesRegex(ValueError, "EmployeeID doit être unique"):
                load_employee_data(duplicate_path)

    def test_loader_reports_disjoint_row_rejection_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "employees.csv"
            pd.DataFrame(
                [
                    ["1", "", 80, 40, 75],
                    ["2", "IT", "invalid", 40, 70],
                    ["3", "HR", 70, 0, 60],
                    ["4", "Sales", 82, 38, 90],
                ],
                columns=[
                    "EmployeeID",
                    "Department",
                    "PerformanceScore",
                    "HoursWorked",
                    "Satisfaction",
                ],
            ).to_csv(path, index=False)
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                loaded = load_employee_data(path)

            self.assertEqual(len(loaded), 1)
            self.assertIn("3 ligne(s) écartée(s)", output.getvalue())
            self.assertIn("identifiant/département manquant(s) : 1", output.getvalue())
            self.assertIn("valeur numérique invalide/non finie : 1", output.getvalue())
            self.assertIn("heures <= 0 : 1", output.getvalue())

    def test_loader_reports_missing_required_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "incomplete.csv"
            path.write_text("EmployeeID,Department\n1,Sales\n", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "Colonnes manquantes"):
                load_employee_data(path)

    def test_loader_reads_semicolon_csv_with_utf8_bom(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "employees.csv"
            path.write_text(
                "EmployeeID;Department;PerformanceScore;HoursWorked;Satisfaction\n"
                "E001;Équipe;78;40;82\n",
                encoding="utf-8-sig",
            )

            loaded = load_employee_data(path, delimiter=";")

            self.assertEqual(loaded.loc[0, "Department"], "Équipe")

    def test_loader_reads_configured_legacy_encoding(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "employees.csv"
            path.write_text(
                "EmployeeID;Department;PerformanceScore;HoursWorked;Satisfaction\n"
                "E001;Réception;78;40;82\n",
                encoding="cp1252",
            )

            loaded = load_employee_data(
                path, delimiter=";", encoding="cp1252"
            )

            self.assertEqual(loaded.loc[0, "Department"], "Réception")

    def test_delimiter_must_be_one_character(self):
        with self.assertRaises(SystemExit):
            parse_args(["--delimiter", ";;"])

    def test_contribution_score_is_bounded_and_preserves_input(self):
        data = pd.DataFrame(
            {
                "EmployeeID": [1, 2, 3],
                "Department": ["Sales", "IT", "HR"],
                "PerformanceScore": [60, 80, 90],
                "HoursWorked": [40, 40, 45],
                "Satisfaction": [70, 80, 90],
            }
        )

        scored = calculate_contribution_score(data)

        self.assertNotIn("ScoreContribution", data.columns)
        self.assertTrue(scored["ScoreContribution"].between(0, 100).all())
        self.assertEqual(
            scored.sort_values("ScoreContribution").iloc[-1]["EmployeeID"], 3
        )

    def test_demo_cli_writes_all_outputs_to_requested_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--top",
                    "3",
                    "--output-dir",
                    directory,
                ],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            expected_outputs = {
                "hr_analytics_demo.csv",
                "classement_employes.csv",
                "statistiques_departements.csv",
                "correlations.csv",
                "valeurs_atypiques.csv",
                "rapport_synthese.md",
                "top_employes.png",
                "distribution_performance.png",
                "distribution_hours.png",
                "performance_by_department.png",
                "hours_by_department.png",
                "correlation_matrix.png",
            }
            self.assertTrue(
                expected_outputs.issubset(
                    {path.name for path in Path(directory).iterdir()}
                )
            )
            department_stats = pd.read_csv(
                Path(directory) / "statistiques_departements.csv"
            )
            self.assertEqual(
                set(department_stats.columns),
                {"Department", "PerformanceScore", "HoursWorked", "Satisfaction"},
            )
            self.assertEqual(len(department_stats), 6)
            correlations = pd.read_csv(Path(directory) / "correlations.csv")
            self.assertEqual(
                list(correlations.columns),
                [
                    "Variable",
                    "PerformanceScore",
                    "HoursWorked",
                    "Satisfaction",
                    "Age",
                ],
            )
            performance_correlation = correlations.loc[
                correlations["Variable"] == "PerformanceScore",
                "PerformanceScore",
            ].iloc[0]
            self.assertAlmostEqual(performance_correlation, 1)
            outlier_report = pd.read_csv(
                Path(directory) / "valeurs_atypiques.csv"
            )
            self.assertEqual(
                set(outlier_report.columns),
                {
                    "EmployeeID",
                    "Department",
                    "Measure",
                    "Value",
                    "LowerBound",
                    "UpperBound",
                },
            )
            self.assertGreater(len(outlier_report), 0)
            self.assertTrue(
                (
                    (outlier_report["Value"] < outlier_report["LowerBound"])
                    | (outlier_report["Value"] > outlier_report["UpperBound"])
                ).all()
            )
            summary_report = (Path(directory) / "rapport_synthese.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("Lignes analysées : 200", summary_report)
            self.assertIn("Satisfaction moyenne", summary_report)
            self.assertNotIn("EmployeeID", summary_report)
            self.assertNotIn("ScoreContribution", summary_report)
            with (Path(directory) / "classement_employes.csv").open(
                newline="", encoding="utf-8"
            ) as file:
                ranking = list(csv.DictReader(file))
            self.assertEqual(len(ranking), 200)
            self.assertEqual(ranking[0]["Rang"], "1")

    def test_csv_cli_uses_input_and_does_not_create_demo_data(self):
        with tempfile.TemporaryDirectory() as directory:
            data_path = Path(directory) / "employees.csv"
            output_dir = Path(directory) / "results"
            pd.DataFrame(
                [
                    ["E001", "Sales", 78, 40, 82, "Junior", 28],
                    ["E002", "IT", 85, 42, 76, "Senior", 35],
                    ["E003", "HR", 71, 37, 88, "Mid", 42],
                ],
                columns=[
                    "EmployeeID",
                    "Department",
                    "PerformanceScore",
                    "HoursWorked",
                    "Satisfaction",
                    "Segment",
                    "Age",
                ],
            ).to_csv(data_path, index=False)

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--data",
                    str(data_path),
                    "--top",
                    "2",
                    "--output-dir",
                    str(output_dir),
                ],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((output_dir / "classement_employes.csv").is_file())
            self.assertFalse((output_dir / "hr_analytics_demo.csv").exists())


if __name__ == "__main__":
    unittest.main()
