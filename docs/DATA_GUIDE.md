# Préparer les données d'entrée

## Utiliser le modèle

Le fichier [`hr_data_template.csv`](../examples/hr_data_template.csv) montre
le format accepté. Ses identifiants et ses valeurs sont fictifs : le fichier
sert de modèle, pas de données de référence sur une entreprise.

Le CSV doit avoir une ligne d'en-tête. Les noms de colonnes doivent respecter
la casse indiquée :

| Champ | Obligatoire | Validation |
|---|---:|---|
| `EmployeeID` | Oui | Non vide et unique après nettoyage |
| `Department` | Oui | Non vide |
| `PerformanceScore` | Oui | Numérique fini |
| `HoursWorked` | Oui | Numérique fini et strictement supérieur à zéro |
| `Satisfaction` | Oui | Numérique fini |
| `Segment` | Non | Catégorie affichée dans les statistiques par segment |
| `Age` | Non | Converti en nombre pour la corrélation ; valeur invalide ignorée |

Une ligne est écartée si l'identifiant ou le département manque, si une valeur
numérique obligatoire est vide/non numérique/non finie, ou si les heures sont
inférieures ou égales à zéro. Le rapport terminal répartit les rejets en
catégories sans double comptage. Si l'identifiant d'une ligne valide apparaît
plusieurs fois, l'analyse s'arrête pour éviter d'attribuer plusieurs rangs au
même identifiant.

## Délimiteur et encodage

Le délimiteur par défaut est la virgule et l'encodage par défaut est
`utf-8-sig`, compatible avec UTF-8 avec ou sans BOM. Pour les exports
francophones séparés par des points-virgules :

```bash
python projet2_analyse_employes.py \
  --data export.csv \
  --delimiter ';' \
  --encoding utf-8-sig \
  --output-dir results
```

Pour un fichier historique encodé en Windows-1252, remplacer l'encodage par
`cp1252`. Le séparateur doit être un seul caractère.

## Préparer un export réel

1. Obtenir l'autorisation nécessaire avant d'extraire ou de traiter des données.
2. Exporter une ligne par personne et les cinq colonnes obligatoires.
3. Vérifier les en-têtes, le séparateur, l'encodage et les identifiants en
   doublon avant l'analyse.
4. Utiliser un dossier de sortie distinct et protégé ; ne pas publier les
   résultats contenant des données personnelles.

Ne pas ajouter au dépôt Git un export RH réel. Pour les règles d'utilisation
et de confidentialité, consulter le [guide d'usage responsable](RESPONSIBLE_USE.md).
