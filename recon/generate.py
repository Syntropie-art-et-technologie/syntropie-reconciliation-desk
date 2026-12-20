"""Génération déterministe du jeu de démonstration : 1 000 opérations synthétiques.

Trois sources fictives racontent les mêmes mouvements d'une trésorerie
crypto d'entreprise fictive :

- `plateforme` : exports d'une plateforme d'échange (achats, ventes, dépôts,
  retraits, frais) ;
- `portefeuille` : mouvements observés sur les portefeuilles de l'entreprise ;
- `comptabilite` : écritures saisies dans l'outil comptable.

Le générateur (graine fixe) introduit volontairement les quatre familles
d'écarts que le rapprochement doit retrouver :

- opérations propres, présentes dans les trois sources (rapprochées) ;
- opérations présentes en plateforme et portefeuille, sans pièce
  justificative jointe (en attente de justificatif) ;
- opérations saisies deux fois dans une source (doublons possibles) ;
- opérations divergentes : montant différent entre sources, ou présente
  dans une seule source (écarts à examiner).

Aucune donnée réelle : montants, adresses et références sont synthétiques.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

ACTIFS = ["ETH", "USDC", "DAI", "WBTC"]
TYPES = ["achat", "vente", "depot", "retrait", "frais", "reception", "envoi"]


@dataclass
class Operation:
    """Une ligne d'opération dans une source."""

    source: str          # plateforme | portefeuille | comptabilite
    reference: str       # référence propre à la source
    cle: str             # identifiant métier partagé quand l'opération est la même
    date: str            # AAAA-MM-JJ
    type: str
    actif: str
    montant: float       # en unités d'actif, signé (+ entrée, - sortie)
    contrepartie: str
    justificatif: bool   # une pièce est jointe à l'opération


def _date(rng: random.Random) -> str:
    return f"2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"


def generer_jeu(n_propres: int = 880, graine: int = 20261220) -> list[Operation]:
    """Construit le jeu complet : 1 000 opérations métier, trois sources."""
    rng = random.Random(graine)
    operations: list[Operation] = []

    def emettre(cle: str, type_: str, actif: str, montant: float,
                date: str, contrepartie: str, sources: tuple[str, ...],
                justificatif: bool = True) -> None:
        for source in sources:
            operations.append(Operation(
                source=source,
                reference=f"{source[:4].upper()}-{cle}",
                cle=cle,
                date=date,
                type=type_,
                actif=actif,
                montant=montant,
                contrepartie=contrepartie,
                justificatif=justificatif,
            ))

    trois = ("plateforme", "portefeuille", "comptabilite")

    # 1) Opérations propres : présentes dans les trois sources, justificatif joint.
    for i in range(n_propres):
        type_ = rng.choice(TYPES)
        montant = round(rng.uniform(0.01, 12.0), 4)
        if type_ in ("vente", "retrait", "frais", "envoi"):
            montant = -montant
        emettre(f"OP-{i + 1:04d}", type_, rng.choice(ACTIFS), montant,
                _date(rng), f"contrepartie-{rng.randint(1, 40):02d}", trois)

    # 2) En attente de justificatif : plateforme + portefeuille, pièce absente.
    for j in range(60):
        type_ = rng.choice(TYPES)
        montant = round(rng.uniform(0.01, 5.0), 4)
        if type_ in ("vente", "retrait", "frais", "envoi"):
            montant = -montant
        emettre(f"ATT-{j + 1:03d}", type_, rng.choice(ACTIFS), montant,
                _date(rng), f"contrepartie-{rng.randint(1, 40):02d}",
                ("plateforme", "portefeuille"), justificatif=False)

    # 3) Doublons possibles : 30 opérations propres saisies une seconde fois
    #    dans la source comptabilité, sous une référence distincte.
    propres = [op for op in operations if op.source == "comptabilite"
               and op.cle.startswith("OP-")]
    for op in rng.sample(propres, 30):
        operations.append(Operation(
            source="comptabilite",
            reference=f"COMP-{op.cle}-BIS",
            cle=op.cle,
            date=op.date,
            type=op.type,
            actif=op.actif,
            montant=op.montant,
            contrepartie=op.contrepartie,
            justificatif=op.justificatif,
        ))

    # 4a) Écarts de montant : 30 opérations dont la comptabilité diverge.
    for k in range(30):
        type_ = rng.choice(TYPES)
        montant = round(rng.uniform(0.5, 8.0), 4)
        if type_ in ("vente", "retrait", "frais", "envoi"):
            montant = -montant
        cle = f"ECA-{k + 1:03d}"
        date, actif = _date(rng), rng.choice(ACTIFS)
        cp = f"contrepartie-{rng.randint(1, 40):02d}"
        emettre(cle, type_, actif, montant, date, cp,
                ("plateforme", "portefeuille"))
        operations.append(Operation(
            source="comptabilite", reference=f"COMP-{cle}", cle=cle, date=date,
            type=type_, actif=actif, montant=round(montant * 1.1, 4),
            contrepartie=cp, justificatif=True,
        ))

    # 4b) Écarts de présence : 30 opérations vues par une seule source.
    for k in range(30):
        source = rng.choice(["plateforme", "portefeuille", "comptabilite"])
        type_ = rng.choice(TYPES)
        montant = round(rng.uniform(0.01, 6.0), 4)
        if type_ in ("vente", "retrait", "frais", "envoi"):
            montant = -montant
        cle = f"ORP-{k + 1:03d}"
        operations.append(Operation(
            source=source, reference=f"{source[:4].upper()}-{cle}", cle=cle,
            date=_date(rng), type=type_, actif=rng.choice(ACTIFS),
            montant=montant, contrepartie=f"contrepartie-{rng.randint(1, 40):02d}",
            justificatif=True,
        ))

    return operations
