# Lire les fichiers de résultats

Chaque exécution écrit ses résultats dans le dossier passé à `--output-dir`.
Les fichiers portant le même nom sont remplacés si ce dossier est réutilisé.
Choisir un nouveau dossier pour conserver plusieurs exécutions.

| Fichier | Contenu | Peut contenir des données personnelles |
|---|---|---:|
| `rapport_synthese.md` | Nombre de lignes, moyennes et nombre de valeurs atypiques | Non, résumé agrégé |
| `statistiques_departements.csv` | Moyennes de performance, heures et satisfaction par département | Indirectement, si un groupe est très petit |
| `correlations.csv` | Matrice de corrélations de Pearson | Non, coefficients agrégés |
| `valeurs_atypiques.csv` | Identifiant, département, mesure, valeur et bornes IQR | Oui |
| `classement_employes.csv` | Rang, identifiant, département, mesures et score exploratoire | Oui |
| `top_employes.png` | Graphique de classement avec identifiants et départements | Oui |
| `distribution_performance.png` | Histogramme des scores | Non, agrégé |
| `distribution_hours.png` | Histogramme des heures | Non, agrégé |
| `performance_by_department.png` | Boîtes à moustaches par département | Potentiellement, si groupe très réduit |
| `hours_by_department.png` | Boîtes à moustaches par département | Potentiellement, si groupe très réduit |
| `correlation_matrix.png` | Carte thermique des corrélations | Non, coefficients agrégés |
| `hr_analytics_demo.csv` | Jeu synthétique de démonstration ; généré uniquement sans `--data` | Non, données fictives |

Le rapport Markdown ne donne pas de classement individuel. Les autres exports
peuvent révéler des informations RH lorsqu'ils sont générés à partir de
données réelles : les conserver dans un emplacement protégé, limiter leur
partage et supprimer les copies temporaires conformément aux règles de
l'organisation.

Les moyennes par département ne sont pas directement comparables sans
examiner la taille des groupes et la qualité des mesures. Les graphiques
donnent des vues complémentaires ; ils ne remplacent pas l'analyse des
conditions de collecte.
