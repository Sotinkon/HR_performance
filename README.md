# HR Performance — analyse descriptive des performances

Projet pédagogique d'analyse de données RH avec Python. Il génère un jeu de
données synthétiques ou analyse un fichier CSV, calcule des statistiques
descriptives, repère les valeurs atypiques avec la règle des 1,5 × IQR et
produit des graphiques ainsi qu'un classement exploratoire.

## Installation

Python 3.12 ou supérieur est requis par les versions actuelles des dépendances
non épinglées.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Utilisation

Depuis le dossier du projet :

```bash
# Générer les données de démonstration et tous les résultats dans ./results
python projet2_analyse_employes.py --output-dir results

# Analyser son propre CSV, n'afficher que les cinq premiers du classement
python projet2_analyse_employes.py --data mon_export.csv --top 5 --output-dir results

# Lire un export séparé par des points-virgules et encodé en Windows-1252
python projet2_analyse_employes.py --data mon_export.csv --delimiter ';' --encoding cp1252

# Afficher l'aide
python projet2_analyse_employes.py --help
```

Sans `--data`, le script génère 200 employés synthétiques avec une graine
aléatoire fixe : les mêmes données sont recréées à chaque exécution. Le CSV de
démonstration est enregistré sous `hr_analytics_demo.csv` dans le dossier de
sortie. Sans `--output-dir`, les fichiers sont écrits dans le dossier courant.

## Format du CSV d'entrée

Les noms de colonnes sont sensibles à la casse. Les colonnes suivantes sont
obligatoires :

| Colonne | Contenu attendu |
|---|---|
| `EmployeeID` | Identifiant renseigné et unique par ligne |
| `Department` | Département renseigné |
| `PerformanceScore` | Valeur numérique de performance |
| `HoursWorked` | Nombre d'heures strictement supérieur à zéro |
| `Satisfaction` | Valeur numérique de satisfaction |

`Segment` et `Age` sont facultatives. `Age`, si présente, doit être numérique
pour contribuer à la matrice de corrélation. Les lignes sans identifiant ou
département, avec des valeurs requises manquantes/non numériques/non finies,
ou avec zéro heure ou moins, sont exclues. Le terminal indique le nombre
écarté par catégorie, sans double comptage.
Les identifiants en double et les colonnes obligatoires absentes provoquent
une erreur explicite.
Par défaut, le séparateur est la virgule et l'encodage est `utf-8-sig` (UTF-8
avec ou sans marque BOM). Utiliser `--delimiter` et `--encoding` pour adapter
ces valeurs à l'export source.

Un [modèle CSV fictif complet](examples/hr_data_template.csv) est fourni. Exemple minimal :

```csv
EmployeeID,Department,PerformanceScore,HoursWorked,Satisfaction
E001,Sales,78,40,82
E002,IT,85,42,76
E003,HR,71,37,88
```

## Résultats

Le dossier indiqué par `--output-dir` contient :

- `hr_analytics_demo.csv` — uniquement lorsque le script génère les données ;
- `classement_employes.csv` — classement complet avec rang et score ;
- `statistiques_departements.csv` — moyennes des indicateurs par département ;
- `correlations.csv` — matrice de corrélation exploitable en tableur ;
- `valeurs_atypiques.csv` — valeurs signalées et bornes IQR utilisées ;
- `rapport_synthese.md` — résumé agrégé sans identifiants individuels ;
- `top_employes.png` — visualisation des N premiers ;
- `distribution_performance.png` et `distribution_hours.png` ;
- `performance_by_department.png` et `hours_by_department.png` ;
- `correlation_matrix.png`.

Les statistiques et les valeurs atypiques sont également affichées dans le
terminal.

## Méthodes et limites

La détection des valeurs atypiques utilise les bornes
`Q1 - 1,5 × IQR` et `Q3 + 1,5 × IQR`, séparément pour les scores de performance
et les heures travaillées. Le score de contribution combine les rangs
centiles de la performance (50 %), de la performance par heure (30 %) et de la
satisfaction (20 %). Il est exploratoire, dépend de ces pondérations choisies
pour l'exercice et ne mesure pas une contribution professionnelle objective.

Les données de démonstration sont fictives ; leurs statistiques ne décrivent
aucune entreprise. Les corrélations ne démontrent pas de lien de cause à effet.
Ne pas utiliser ce script, son score ou son classement pour prendre des
décisions d'embauche, de rémunération, de promotion ou de licenciement. Pour
des données réelles, vérifier leur qualité, leur base légale, leur
confidentialité et l'équité de toute analyse avec les personnes compétentes.
Les détails des calculs et leurs limites sont décrits dans le
[guide méthodologique](docs/METHODOLOGY.md).

## Tests

```bash
python -m unittest discover -s tests -v
```

La même commande est exécutée automatiquement par GitHub Actions sur Python
3.12 et 3.13 pour les pushes sur `main` et les pull requests.

## Documentation complémentaire

- [Vue d'ensemble du projet](docs/PROJECT_OVERVIEW.md)
- [Préparer un fichier CSV](docs/DATA_GUIDE.md)
- [Méthodes d'analyse](docs/METHODOLOGY.md)
- [Fichiers de résultats](docs/OUTPUTS.md)
- [Usage responsable et confidentialité](docs/RESPONSIBLE_USE.md)
- [Dépannage et développement](docs/DEVELOPMENT.md)
