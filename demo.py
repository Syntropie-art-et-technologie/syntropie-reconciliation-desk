#!/usr/bin/env python3
"""Démonstration du Reconciliation Desk : génération, rapprochement, sorties.

    python3 demo.py [--sortie data]

Génère le jeu synthétique de 1 000 opérations métier (trois sources),
rapproche, puis écrit deux fichiers CSV dans le dossier de sortie :
`correspondance.csv` (table complète) et `exceptions.csv` (attentes,
doublons et écarts à examiner). La synthèse est affichée sur la console.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from recon import generer_jeu, rapprocher
from recon.reconcile import exceptions, synthese

CHAMPS = ["cle", "categorie", "date", "type", "actif", "montant",
          "ref_plateforme", "ref_portefeuille", "ref_comptabilite", "motif"]


def ligne_csv(ligne) -> dict:
    return {
        "cle": ligne.cle,
        "categorie": ligne.categorie,
        "date": ligne.date,
        "type": ligne.type,
        "actif": ligne.actif,
        "montant": ligne.montant,
        "ref_plateforme": ligne.references.get("plateforme", ""),
        "ref_portefeuille": ligne.references.get("portefeuille", ""),
        "ref_comptabilite": ligne.references.get("comptabilite", ""),
        "motif": ligne.motif,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Syntropie Reconciliation Desk — démonstration")
    parser.add_argument("--sortie", default="data", help="Dossier des CSV produits")
    args = parser.parse_args(argv)

    operations = generer_jeu()
    lignes = rapprocher(operations)
    compte = synthese(lignes)
    exc = exceptions(lignes)

    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    for nom, contenu in (("correspondance.csv", lignes), ("exceptions.csv", exc)):
        with (sortie / nom).open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CHAMPS)
            writer.writeheader()
            for ligne in contenu:
                writer.writerow(ligne_csv(ligne))

    print(f"Opérations métier rapprochées : {len(lignes)}")
    print(f"Lignes sources traitées       : {len(operations)}")
    for categorie in ("rapprochee", "attente_justificatif", "doublon_possible", "ecart_a_examiner"):
        print(f"  {categorie:22s} {compte.get(categorie, 0):5d}")
    print(f"Exceptions à examiner          : {len(exc)}")
    print(f"Sorties : {sortie / 'correspondance.csv'} ; {sortie / 'exceptions.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
