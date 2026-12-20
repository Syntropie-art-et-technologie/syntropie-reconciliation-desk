"""Rapprochement technique des opérations entre les trois sources.

Chaque groupe d'opérations partageant la même clé métier reçoit une
catégorie, exactement une :

- `rapprochee` : présente dans les trois sources, montants concordants,
  une seule ligne par source, justificatif joint ;
- `attente_justificatif` : concordante entre les sources présentes, mais
  la pièce justificative manque ;
- `doublon_possible` : une source contient plusieurs lignes pour la même
  opération ;
- `ecart_a_examiner` : montant divergent entre sources, ou opération
  présente dans une seule source.

Sorties : la table de correspondance (une ligne par opération métier, avec
les références de chaque source) et la liste des exceptions (tout ce qui
demande un examen humain : attentes, doublons, écarts).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .generate import Operation

SOURCES = ("plateforme", "portefeuille", "comptabilite")
TOLERANCE = 0.0001  # écart de montant toléré entre sources


@dataclass
class LigneCorrespondance:
    cle: str
    categorie: str
    date: str
    type: str
    actif: str
    montant: float
    references: dict[str, str] = field(default_factory=dict)
    motif: str = ""


def rapprocher(operations: list[Operation]) -> list[LigneCorrespondance]:
    groupes: dict[str, list[Operation]] = {}
    for op in operations:
        groupes.setdefault(op.cle, []).append(op)

    lignes: list[LigneCorrespondance] = []
    for cle in sorted(groupes):
        groupe = groupes[cle]
        par_source: dict[str, list[Operation]] = {}
        for op in groupe:
            par_source.setdefault(op.source, []).append(op)
        base = groupe[0]
        references = {
            source: ", ".join(op.reference for op in par_source.get(source, []))
            for source in SOURCES
        }

        montants = {op.montant for op in groupe}
        concordant = (max(montants) - min(montants)) <= TOLERANCE
        doublon = any(len(ops) > 1 for ops in par_source.values())
        presentes = set(par_source)
        sans_justificatif = any(not op.justificatif for op in groupe)

        if doublon:
            categorie = "doublon_possible"
            source_double = next(s for s, ops in par_source.items() if len(ops) > 1)
            motif = f"{len(par_source[source_double])} lignes dans la source {source_double}"
        elif not concordant:
            categorie = "ecart_a_examiner"
            motif = "montants divergents entre sources : " + ", ".join(
                f"{op.source}={op.montant}" for op in groupe
            )
        elif len(presentes) == 1:
            categorie = "ecart_a_examiner"
            motif = "opération présente uniquement dans : " + ", ".join(sorted(presentes))
        elif sans_justificatif:
            categorie = "attente_justificatif"
            motif = "pièce justificative absente"
        else:
            categorie = "rapprochee"
            motif = "trois sources concordantes, justificatif joint"

        lignes.append(LigneCorrespondance(
            cle=cle,
            categorie=categorie,
            date=base.date,
            type=base.type,
            actif=base.actif,
            montant=base.montant,
            references=references,
            motif=motif,
        ))
    return lignes


def synthese(lignes: list[LigneCorrespondance]) -> dict[str, int]:
    compte: dict[str, int] = {}
    for ligne in lignes:
        compte[ligne.categorie] = compte.get(ligne.categorie, 0) + 1
    return compte


def exceptions(lignes: list[LigneCorrespondance]) -> list[LigneCorrespondance]:
    return [l for l in lignes if l.categorie != "rapprochee"]
