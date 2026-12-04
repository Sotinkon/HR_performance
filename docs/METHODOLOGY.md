# Méthodes d'analyse

## Statistiques descriptives

Le programme affiche les statistiques descriptives globales de pandas et les
moyennes de `PerformanceScore`, `HoursWorked` et `Satisfaction` par
département. Si `Segment` existe, il calcule pour ces champs la moyenne, la
médiane et l'écart-type par segment. Ces valeurs décrivent uniquement les
lignes conservées après validation.

## Valeurs atypiques : règle des 1,5 × IQR

Pour chaque mesure étudiée, les quartiles sont calculés séparément :

```text
IQR = Q3 - Q1
borne basse = Q1 - 1,5 × IQR
borne haute = Q3 + 1,5 × IQR
```

Une valeur est signalée si elle est strictement sous la borne basse ou
strictement au-dessus de la borne haute. Être signalé ne signifie pas qu'une
valeur est erronée : c'est un point à vérifier dans son contexte.

## Corrélations

La matrice utilise la corrélation de Pearson calculée par pandas entre les
colonnes numériques `PerformanceScore`, `HoursWorked`, `Satisfaction` et,
si elle existe, `Age`. Une corrélation décrit une association linéaire ; elle
ne prouve ni causalité ni mécanisme. Les petits échantillons, les valeurs
atypiques et les données manquantes peuvent modifier les coefficients.

## Score exploratoire

Pour chaque personne, le script calcule `Efficacite = PerformanceScore /
HoursWorked`, puis convertit chaque critère en rang centile avec pandas :

| Critère | Pondération |
|---|---:|
| Performance | 50 % |
| Efficacité | 30 % |
| Satisfaction | 20 % |

Le score final est la somme pondérée des rangs centiles, multipliée par 100.
Les ex æquo reçoivent un rang moyen. Les pondérations sont des choix
pédagogiques fixes, et le classement est relatif au fichier analysé : ajouter
ou retirer des lignes peut changer les rangs et le score.

Le score n'est pas validé scientifiquement et ne mesure pas une contribution
objective. Il ne faut pas l'utiliser pour évaluer ou classer des personnes
dans un contexte professionnel réel. Lire également le guide
[d'usage responsable](RESPONSIBLE_USE.md).
