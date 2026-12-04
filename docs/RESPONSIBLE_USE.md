# Confidentialité et usage responsable

## Portée

Ce dépôt est un exercice d'analyse descriptive, pas un outil de décision RH.
Le jeu généré par défaut est synthétique et ne représente aucun employeur.
Les exemples ne démontrent pas que les variables retenues mesurent la
performance ou la contribution au travail.

## Avant d'utiliser des données réelles

- Confirmer que l'organisation a une finalité précise et une autorisation
  appropriée pour chaque champ traité.
- Ne collecter que les colonnes nécessaires et éviter les attributs sensibles
  ou les variables de substitution non justifiées.
- Limiter l'accès aux exports et aux résultats individuels aux personnes
  autorisées.
- Choisir une durée de conservation et supprimer les copies lorsque la finalité
  est terminée.
- Vérifier les règles applicables avec les responsables juridiques, sécurité,
  protection des données et ressources humaines.
- Ne jamais committer un export, un classement réel ou des graphiques issus de
  données confidentielles.

## Limites d'interprétation

Les moyennes et corrélations peuvent masquer des écarts de contexte, des
échantillons réduits et des biais de collecte. Les valeurs atypiques ne sont
pas nécessairement des erreurs. Le score de contribution est relatif à
l'échantillon, dépend de pondérations arbitraires et récompense une combinaison
spécifique de variables choisies pour l'exercice.

Ne pas utiliser les scores, classements, corrélations ou valeurs atypiques pour
prendre ou recommander une décision individuelle d'embauche, de rémunération,
de promotion, de discipline ou de licenciement. Ne pas traiter une corrélation
comme une preuve de cause à effet. Une analyse agrégée peut elle-même exposer
des personnes lorsque les groupes sont petits.

## Partage et stockage

Par défaut, les fichiers de sortie sont écrits localement. `--output-dir` peut
les orienter vers un dossier protégé, mais ne chiffre pas ce dossier et ne
modifie pas ses permissions. Avant tout partage, vérifier chaque fichier
produit, son contenu et les règles de l'organisation ; le rapport de synthèse
agrégé est le seul fichier prévu pour éviter les identifiants individuels.
