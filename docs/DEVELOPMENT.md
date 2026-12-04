# Développement et dépannage

## Environnement de développement

Les dépendances non épinglées du fichier `requirements.txt` exigent Python
3.12 ou supérieur dans l'environnement vérifié. Créer un environnement dédié
et installer les dépendances avant de lancer les tests :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Le parcours d'intégration lance le CLI dans des répertoires temporaires. Il ne
doit pas créer de données de test ou de graphiques dans la racine du dépôt.
Après une modification, vérifier aussi `git status` et ne jamais ajouter un
export RH ou des résultats issus de données réelles.

GitHub Actions exécute la même suite de tests à chaque push sur `main` et pour
les pull requests ciblant `main`, sur Python 3.12 et 3.13.

## Dépannage

| Symptôme | Vérification / solution |
|---|---|
| `ModuleNotFoundError` | Activer `.venv`, puis exécuter `python -m pip install -r requirements.txt`. |
| `Fichier introuvable` | Vérifier le chemin passé à `--data` et les permissions de lecture. |
| Colonnes manquantes | Corriger les en-têtes pour respecter les noms exacts documentés dans le [guide des données](DATA_GUIDE.md). |
| Erreur de décodage | Fournir l'encodage correct avec `--encoding`, par exemple `cp1252`. |
| Colonnes CSV mal lues | Fournir le séparateur source avec `--delimiter ';'`. |
| Aucune ligne exploitable | Examiner le message de nettoyage, les cellules vides et les valeurs numériques. |
| Identifiants en double | Corriger l'export afin d'avoir un identifiant unique par ligne. |
| Erreur d'écriture | Choisir un dossier de sortie accessible avec `--output-dir`. |
| Tests non trouvés | Lancer la commande de test depuis la racine `HR_performance`. |

## Contribuer

Garder les changements liés à l'analyse descriptive et aux objectifs
pédagogiques. Ajouter des tests pour les nouveaux comportements visibles,
mettre à jour les guides concernés et vérifier l'ensemble des tests avant de
proposer un changement. N'ajouter de nouvelles dépendances que si une
fonctionnalité le nécessite.
