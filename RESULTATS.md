# Résultats d'exécution — syntropie-reconciliation-desk

Exécutions réelles du 20 décembre 2026 (Python 3.12.3).

## Démonstration

```
$ python3 demo.py
Opérations métier rapprochées : 1000
Lignes sources traitées       : 2910
  rapprochee                 850
  attente_justificatif        60
  doublon_possible            30
  ecart_a_examiner            60
Exceptions à examiner          : 150
Sorties : data/correspondance.csv ; data/exceptions.csv
```

La table de correspondance produite compte 1 001 lignes (en-tête + 1 000 opérations) ; la liste des exceptions en compte 151 (en-tête + 150). La répartition obtenue correspond exactement aux écarts semés par le générateur : 880 opérations propres dont 30 doublées en comptabilité (850 rapprochées + 30 doublons), 60 opérations sans justificatif, 30 écarts de montant et 30 opérations orphelines.

## Tests

```
$ python3 -m unittest discover -s tests
Ran 10 tests in 0.036s
OK
```

10 tests : cardinalité du jeu (1 000 opérations métier), déterminisme de la génération à graine fixe, synthèse exacte des quatre catégories, une catégorie par opération, références des trois sources présentes pour une opération rapprochée, détection des doublons dans la source comptabilité, motif des écarts de montant, écarts des opérations orphelines, classement des 60 attentes de justificatif, et comptage des exceptions (150 = tout sauf les rapprochées).
