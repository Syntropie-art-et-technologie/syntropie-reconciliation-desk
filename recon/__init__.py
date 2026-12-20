"""Syntropie Reconciliation Desk — rapprochement technique d'opérations.

Outil informatique de rapprochement entre trois sources d'opérations
(plateforme, portefeuille, comptabilité) sur des données synthétiques.
La qualification comptable des opérations relève des experts-comptables ;
ce module produit une table de correspondance et une liste d'exceptions
à examiner par un humain.
"""

from .generate import generer_jeu
from .reconcile import rapprocher

__all__ = ["generer_jeu", "rapprocher"]
