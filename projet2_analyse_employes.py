"""Explore employee performance data and generate descriptive reports.

Without ``--data``, the script creates a reproducible synthetic dataset.
With ``--data``, it analyses a CSV export with the required HR columns.
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


sns.set_theme(style="whitegrid")

REQUIRED_COLUMNS = [
    "EmployeeID",
    "Department",
    "PerformanceScore",
    "HoursWorked",
    "Satisfaction",
]
NUMERIC_COLUMNS = ["PerformanceScore", "HoursWorked", "Satisfaction"]
SCORE_WEIGHTS = {"Performance": 0.5, "Efficacite": 0.3, "Satisfaction": 0.2}


def parse_delimiter(value):
    """Validate a one-character CSV delimiter for argparse."""
    if len(value) != 1:
        raise argparse.ArgumentTypeError("le séparateur doit être un seul caractère")
    return value


def parse_args(argv=None):
    """Parse command-line options."""
    parser = argparse.ArgumentParser(
        description="Analyse descriptive des performances des employés."
    )
    parser.add_argument(
        "--data",
        type=Path,
        help="chemin du fichier CSV à analyser (sinon : données de démonstration)",
    )
    parser.add_argument(
        "--delimiter",
        type=parse_delimiter,
        default=",",
        help="séparateur du CSV d'entrée (défaut : virgule)",
    )
    parser.add_argument(
        "--encoding",
        default="utf-8-sig",
        help="encodage du CSV d'entrée (défaut : utf-8-sig)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="nombre d'employés à afficher (défaut : 10)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("."),
        help="dossier de destination des résultats (défaut : dossier courant)",
    )
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top doit être au moins 1")
    return args


def load_employee_data(path, delimiter=",", encoding="utf-8-sig"):
    """Load and validate a CSV, reporting how many unusable rows were removed."""
    try:
        data = pd.read_csv(path, sep=delimiter, encoding=encoding)
    except FileNotFoundError as error:
        raise ValueError(f"Fichier introuvable : {path}") from error
    except (
        OSError,
        UnicodeDecodeError,
        LookupError,
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
    ) as error:
        raise ValueError(f"Impossible de lire le fichier {path} : {error}") from error

    missing_columns = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing_columns:
        raise ValueError(
            f"Colonnes manquantes dans {path} : {', '.join(missing_columns)}. "
            f"Colonnes obligatoires : {', '.join(REQUIRED_COLUMNS)}"
        )

    data = data.copy()
    data["EmployeeID"] = data["EmployeeID"].astype("string").str.strip()
    data["Department"] = data["Department"].astype("string").str.strip()
    data[["EmployeeID", "Department"]] = data[
        ["EmployeeID", "Department"]
    ].replace("", pd.NA)
    for column in NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if "Age" in data.columns:
        data["Age"] = pd.to_numeric(data["Age"], errors="coerce")

    missing_identity = data[["EmployeeID", "Department"]].isna().any(axis=1)
    invalid_numeric = ~np.isfinite(data[NUMERIC_COLUMNS]).all(axis=1)
    invalid_numeric &= ~missing_identity
    nonpositive_hours = data["HoursWorked"].le(0)
    nonpositive_hours &= ~(missing_identity | invalid_numeric)
    valid_rows = ~(missing_identity | invalid_numeric | nonpositive_hours)
    discarded = int((~valid_rows).sum())
    data = data.loc[valid_rows].reset_index(drop=True)

    if discarded:
        print(
            f"{discarded} ligne(s) écartée(s) : "
            f"identifiant/département manquant(s) : {int(missing_identity.sum())}, "
            f"valeur numérique invalide/non finie : {int(invalid_numeric.sum())}, "
            f"heures <= 0 : {int(nonpositive_hours.sum())}."
        )
    if data.empty:
        raise ValueError("Aucune ligne exploitable dans le fichier.")
    if data["EmployeeID"].duplicated().any():
        duplicates = data.loc[data["EmployeeID"].duplicated(), "EmployeeID"].unique()
        raise ValueError(
            "EmployeeID doit être unique. Identifiants en doublon : "
            + ", ".join(duplicates.astype(str))
        )
    return data


def generate_demo_data():
    """Create the reproducible 200-employee demonstration dataset."""
    rng = np.random.default_rng(42)
    n_employees = 200
    departments = ["Sales", "Marketing", "Finance", "HR", "Operations", "IT"]
    segments = ["Junior", "Mid", "Senior"]

    performance_score = np.clip(
        rng.normal(loc=70, scale=12, size=n_employees), 30, 100
    )
    hours_worked = np.clip(rng.normal(loc=42, scale=5, size=n_employees), 30, 60)
    performance_score[[5, 27, 73]] = [20, 95, 99]
    hours_worked[[12, 56, 145]] = [25, 65, 70]

    return pd.DataFrame(
        {
            "EmployeeID": range(1, n_employees + 1),
            "Department": rng.choice(
                departments,
                size=n_employees,
                p=[0.22, 0.18, 0.16, 0.14, 0.18, 0.12],
            ),
            "Segment": rng.choice(segments, size=n_employees, p=[0.4, 0.4, 0.2]),
            "Satisfaction": np.clip(
                rng.normal(loc=70, scale=15, size=n_employees), 30, 100
            ),
            "PerformanceScore": performance_score,
            "HoursWorked": hours_worked,
            "Age": rng.integers(22, 60, size=n_employees),
        }
    )


def iqr_bounds(data, column):
    """Return lower and upper 1.5×IQR bounds for a numeric column."""
    first_quartile = data[column].quantile(0.25)
    third_quartile = data[column].quantile(0.75)
    interquartile_range = third_quartile - first_quartile
    lower_bound = first_quartile - 1.5 * interquartile_range
    upper_bound = third_quartile + 1.5 * interquartile_range
    return lower_bound, upper_bound


def find_outliers(data, column):
    """Return rows outside the 1.5×IQR range for a numeric column."""
    lower_bound, upper_bound = iqr_bounds(data, column)
    return data.loc[
        (data[column] < lower_bound) | (data[column] > upper_bound)
    ]


def calculate_contribution_score(data):
    """Return a copy with normalized contribution scores in the 0–100 range."""
    scored = data.copy()
    scored["Efficacite"] = scored["PerformanceScore"] / scored["HoursWorked"]
    criteria = {
        "Performance": scored["PerformanceScore"],
        "Efficacite": scored["Efficacite"],
        "Satisfaction": scored["Satisfaction"],
    }
    scored["ScoreContribution"] = 100 * sum(
        SCORE_WEIGHTS[name] * values.rank(pct=True)
        for name, values in criteria.items()
    )
    return scored


def save_visualizations(data, output_dir):
    """Write the analysis charts into the selected output directory."""
    plt.figure(figsize=(12, 6))
    sns.histplot(data["PerformanceScore"], kde=True, bins=20, color="b")
    plt.title("Distribution des scores de performance")
    plt.xlabel("Performance Score")
    plt.ylabel("Effectif")
    plt.tight_layout()
    plt.savefig(output_dir / "distribution_performance.png", dpi=150)
    plt.close()

    plt.figure(figsize=(12, 6))
    sns.histplot(data["HoursWorked"], kde=True, bins=20, color="g")
    plt.title("Distribution des heures travaillées")
    plt.xlabel("Hours Worked")
    plt.ylabel("Effectif")
    plt.tight_layout()
    plt.savefig(output_dir / "distribution_hours.png", dpi=150)
    plt.close()

    plt.figure(figsize=(14, 6))
    sns.boxplot(x="Department", y="PerformanceScore", data=data, color="#8db7d5")
    plt.title("Score de performance par département")
    plt.xlabel("Département")
    plt.ylabel("Performance Score")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(output_dir / "performance_by_department.png", dpi=150)
    plt.close()

    plt.figure(figsize=(14, 6))
    sns.boxplot(x="Department", y="HoursWorked", data=data, color="#9dc9a3")
    plt.title("Heures travaillées par département")
    plt.xlabel("Département")
    plt.ylabel("Hours Worked")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(output_dir / "hours_by_department.png", dpi=150)
    plt.close()

    correlation_columns = [
        column
        for column in ["PerformanceScore", "HoursWorked", "Satisfaction", "Age"]
        if column in data.columns
    ]
    correlation = data[correlation_columns].corr()
    correlation.index.name = "Variable"
    correlation.to_csv(output_dir / "correlations.csv")
    plt.figure(figsize=(8, 6))
    sns.heatmap(correlation, annot=True, cmap="coolwarm", fmt=".2f")
    plt.title("Matrice de corrélation")
    plt.tight_layout()
    plt.savefig(output_dir / "correlation_matrix.png", dpi=150)
    plt.close()
    return correlation


def write_summary_report(data, department_stats, outlier_counts, output_dir):
    """Write an aggregate Markdown report without employee-level records."""
    best_department = department_stats["PerformanceScore"].idxmax()
    report = [
        "# Résumé de l'analyse HR Performance",
        "",
        "## Périmètre",
        "",
        f"- Lignes analysées : {len(data)}",
        f"- Départements : {data['Department'].nunique()}",
        "",
        "## Indicateurs descriptifs",
        "",
        f"- Performance moyenne : {data['PerformanceScore'].mean():.2f}",
        f"- Heures travaillées moyennes : {data['HoursWorked'].mean():.2f}",
        f"- Satisfaction moyenne : {data['Satisfaction'].mean():.2f}",
        f"- Moyenne de performance la plus élevée par département : {best_department}",
        "",
        "## Valeurs atypiques selon la règle IQR",
        "",
        f"- PerformanceScore : {outlier_counts['PerformanceScore']}",
        f"- HoursWorked : {outlier_counts['HoursWorked']}",
        "",
        "## Limites",
        "",
        "Ce résumé est descriptif : il ne démontre pas de causalité et ne constitue "
        "pas une évaluation des personnes. Le score de contribution et les "
        "statistiques ne doivent pas être utilisés pour des décisions individuelles "
        "en matière d'emploi.",
        "",
    ]
    (output_dir / "rapport_synthese.md").write_text(
        "\n".join(report), encoding="utf-8"
    )


def run_analysis(data, top_count, output_dir):
    """Print descriptive results and write all generated files."""
    output_dir.mkdir(parents=True, exist_ok=True)

    print("--- Aperçu du jeu de données ---")
    print(data.head())
    print("\n--- Statistiques descriptives ---")
    print(data.describe(include="all"))

    print("\n--- Moyennes par département ---")
    department_stats = data.groupby("Department")[
        ["PerformanceScore", "HoursWorked", "Satisfaction"]
    ].mean()
    print(department_stats)
    department_stats.to_csv(output_dir / "statistiques_departements.csv")
    if "Segment" in data.columns:
        print("\n--- Statistiques par segment ---")
        print(
            data.groupby("Segment")[
                ["PerformanceScore", "HoursWorked", "Satisfaction"]
            ].agg(["mean", "median", "std"])
        )

    outlier_reports = []
    outlier_counts = {}
    for column in ("PerformanceScore", "HoursWorked"):
        lower_bound, upper_bound = iqr_bounds(data, column)
        outliers = find_outliers(data, column)
        outlier_counts[column] = len(outliers)
        print(f"\n--- Valeurs atypiques {column} ({len(outliers)}) ---")
        print(
            outliers[
                ["EmployeeID", "Department", "PerformanceScore", "HoursWorked"]
            ].to_string(index=False)
        )
        report = outliers[["EmployeeID", "Department"]].copy()
        report["Measure"] = column
        report["Value"] = outliers[column]
        report["LowerBound"] = lower_bound
        report["UpperBound"] = upper_bound
        outlier_reports.append(report)

    pd.concat(outlier_reports, ignore_index=True).to_csv(
        output_dir / "valeurs_atypiques.csv", index=False
    )

    correlation = save_visualizations(data, output_dir)
    write_summary_report(data, department_stats, outlier_counts, output_dir)
    print("\n--- Matrice de corrélation ---")
    print(correlation)
    print(
        "\nVisualisations sauvegardées dans "
        f"{output_dir.resolve()} : distribution_performance.png, distribution_hours.png, "
        "performance_by_department.png, hours_by_department.png, correlation_matrix.png"
    )

    ranking = calculate_contribution_score(data).sort_values(
        "ScoreContribution", ascending=False, kind="stable"
    )
    top = ranking.head(top_count)
    weights_label = ", ".join(
        f"{name} {int(weight * 100)}%" for name, weight in SCORE_WEIGHTS.items()
    )
    print(
        f"\n--- Top {len(top)} des employés par score de contribution "
        f"({weights_label}) ---"
    )
    print(
        top[
            [
                "EmployeeID",
                "Department",
                "PerformanceScore",
                "HoursWorked",
                "Efficacite",
                "Satisfaction",
                "ScoreContribution",
            ]
        ]
        .round(2)
        .to_string(index=False)
    )

    best = ranking.iloc[0]
    print(
        f"\nScore le plus élevé : employé n°{best['EmployeeID']} "
        f"({best['Department']}), {best['ScoreContribution']:.1f}/100. "
        "Ce score exploratoire ne constitue pas une évaluation professionnelle."
    )
    ranking.insert(0, "Rang", range(1, len(ranking) + 1))
    ranking.to_csv(output_dir / "classement_employes.csv", index=False)

    labels = [f"#{employee_id} ({department})" for employee_id, department in zip(
        top["EmployeeID"], top["Department"]
    )]
    plt.figure(figsize=(12, 6))
    sns.barplot(x=top["ScoreContribution"].values, y=labels, color="#45a3e6")
    plt.title(f"Top {len(top)} des employés par score de contribution")
    plt.xlabel("Score de contribution (0-100)")
    plt.ylabel("Employé")
    plt.xlim(0, 100)
    plt.tight_layout()
    plt.savefig(output_dir / "top_employes.png", dpi=150)
    plt.close()
    print(
        f"Classement complet : {output_dir / 'classement_employes.csv'} · "
        f"graphique : {output_dir / 'top_employes.png'}"
    )


def main(argv=None):
    args = parse_args(argv)
    try:
        if args.data:
            employee_data = load_employee_data(
                args.data, delimiter=args.delimiter, encoding=args.encoding
            )
        else:
            employee_data = generate_demo_data()
            args.output_dir.mkdir(parents=True, exist_ok=True)
            employee_data.to_csv(
                args.output_dir / "hr_analytics_demo.csv", index=False
            )
            print(
                "Jeu de données de démonstration sauvegardé dans "
                f"{args.output_dir / 'hr_analytics_demo.csv'}"
            )
        run_analysis(employee_data, args.top, args.output_dir)
    except ValueError as error:
        print(f"Erreur : {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"Erreur d'accès aux fichiers : {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
