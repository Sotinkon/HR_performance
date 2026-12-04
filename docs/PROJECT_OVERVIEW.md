# Vue d'ensemble du projet

## Objectif

Ce projet pédagogique illustre une analyse descriptive de données RH. Il peut
générer un jeu synthétique reproductible ou lire un export CSV fourni par
l'utilisateur, puis produit des statistiques, des graphiques et des fichiers
de résultats.

Il sert à pratiquer :

- le nettoyage et la validation de données avec pandas ;
- les statistiques descriptives et la règle des valeurs atypiques par IQR ;
- les visualisations avec Matplotlib et Seaborn ;
- l'exécution d'un programme Python depuis la ligne de commande ;
- l'écriture et la vérification de tests automatisés.

## Parcours des données

1. `projet2_analyse_employes.py` lit le CSV ou génère le jeu de démonstration.
2. Les champs obligatoires sont vérifiés et les lignes inutilisables sont
   écartées avec un message.
3. Les statistiques par département, les valeurs atypiques, les corrélations
   et le score exploratoire sont calculés.
4. Les résultats sont écrits dans le dossier passé à `--output-dir`.

## Structure actuelle

| Chemin | Rôle |
|---|---|
| `projet2_analyse_employes.py` | Point d'entrée CLI et logique d'analyse |
| `requirements.txt` | Bibliothèques nécessaires à l'exécution |
| `examples/hr_data_template.csv` | Petit exemple fictif pour préparer un CSV |
| `tests/` | Tests unitaires et tests du parcours CLI |
| `docs/` | Guides d'utilisation, méthodes et limites |

## Démarrage

Suivre les instructions d'installation et d'exécution dans le
[README](../README.md). Utiliser uniquement des données fictives ou des données
réelles dont l'utilisation est autorisée.

## Limites de portée

Le programme fournit des descriptions statistiques, pas une explication des
causes d'une performance ni une évaluation professionnelle. Le jeu de
démonstration est artificiel et les pondérations du score sont fixées à titre
d'exercice. Les résultats ne doivent pas servir à prendre des décisions
individuelles concernant l'emploi.
