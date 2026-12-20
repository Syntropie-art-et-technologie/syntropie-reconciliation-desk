# syntropie-reconciliation-desk — rapprochement technique de trésorerie crypto

*Un projet du laboratoire public de [Syntropie](https://syntropie.netlify.app), agence de production et d'ingénierie culturelle — Paris.*
*Contact : syntropie.art@gmail.com · GitHub : [Syntropie-art-et-technologie](https://github.com/Syntropie-art-et-technologie)*

---

## Français

### Ce que démontre ce projet

La méthode **M11 — Réconciliation automatisée de trésorerie crypto** du chantier « Automatisation et économie crypto 2027 » de Syntropie (dossier Sintropia > IA, 03 Offres et commercial) : un outil de rapprochement technique entre les exports des plateformes, les mouvements des portefeuilles et les écritures comptables. C'est le produit pilote « Syntropie Reconciliation Desk » du plan d'actions de janvier 2027, construit en avance de phase le 20 décembre 2026.

Le démonstrateur génère un jeu de **1 000 opérations synthétiques** (graine fixe, entièrement reproductible) racontées par trois sources fictives — plateforme, portefeuille, comptabilité — puis rapproche chaque opération et la classe dans exactement une catégorie :

| Catégorie | Signification | Démonstration |
|---|---|---|
| `rapprochee` | Trois sources concordantes, justificatif joint | 850 |
| `attente_justificatif` | Sources concordantes, pièce justificative absente | 60 |
| `doublon_possible` | Une source contient plusieurs lignes pour la même opération | 30 |
| `ecart_a_examiner` | Montants divergents entre sources, ou opération vue par une seule source | 60 |

Sorties : une **table de correspondance** (une ligne par opération, avec les références de chaque source et le motif du classement) et une **liste d'exceptions** — les 150 lignes qui demandent un examen humain.

### Périmètre

Outil technique de traitement informatique : import, normalisation, rapprochement, détection. **La qualification et la validation comptables des opérations relèvent des experts-comptables** (ordonnance n° 45-2138 du 19 septembre 1945) ; le desk produit la matière vérifiée sur laquelle le professionnel travaille. Accès en lecture seule, aucune détention d'actifs ni de clés privées, données de démonstration entièrement synthétiques. Prix de la méthode M11 — estimation : installation 1 800–5 000 €, connecteur supplémentaire 400–1 200 €, maintenance 250–1 000 €/mois (chantier crypto 2027, prix à valider avant usage externe).

### Architecture

```
syntropie-reconciliation-desk/
├── recon/
│   ├── generate.py    # jeu synthétique déterministe : 1 000 opérations, 3 sources
│   └── reconcile.py   # rapprochement par clé métier, 4 catégories, motifs
├── demo.py            # génération + rapprochement + écriture des CSV
├── data/              # correspondance.csv et exceptions.csv produits par la démo
└── tests/             # tests unitaires (unittest, bibliothèque standard)
```

### Utilisation

Aucune dépendance (Python 3.10+) :

```bash
python3 demo.py            # génère, rapproche, écrit data/correspondance.csv et data/exceptions.csv
python3 -m unittest discover -s tests -v
```

Résultats d'exécution réels : voir [RESULTATS.md](RESULTATS.md).

---

## English

**Syntropie Reconciliation Desk.** A technical reconciliation tool (Syntropie method M11) matching three sources of crypto-treasury operations — platform exports, wallet movements, accounting entries — over a deterministic synthetic dataset of 1,000 business operations. Each operation lands in exactly one category: matched (850), awaiting supporting document (60), possible duplicate (30), discrepancy to review (60). Outputs: a full correspondence table and an exceptions list for human review. The tool is a data-processing instrument only: accounting qualification and validation remain with chartered accountants. Read-only, no asset or key custody, fully synthetic demo data. Real run results in [RESULTATS.md](RESULTATS.md).
