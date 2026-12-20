"""Tests du Reconciliation Desk sur le jeu synthétique de démonstration."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from recon import generer_jeu, rapprocher
from recon.reconcile import exceptions, synthese


class JeuTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.operations = generer_jeu()
        cls.lignes = rapprocher(cls.operations)
        cls.par_cle = {l.cle: l for l in cls.lignes}

    def test_mille_operations_metier(self):
        # 880 propres + 60 attentes + 30 écarts de montant + 30 orphelines.
        self.assertEqual(len(self.lignes), 1000)

    def test_generation_deterministe(self):
        a = generer_jeu()
        b = generer_jeu()
        self.assertEqual(
            [(o.source, o.reference, o.montant) for o in a],
            [(o.source, o.reference, o.montant) for o in b],
        )

    def test_synthese_exacte(self):
        compte = synthese(self.lignes)
        self.assertEqual(compte["rapprochee"], 850)
        self.assertEqual(compte["attente_justificatif"], 60)
        self.assertEqual(compte["doublon_possible"], 30)
        self.assertEqual(compte["ecart_a_examiner"], 60)

    def test_une_categorie_par_operation(self):
        categories = {"rapprochee", "attente_justificatif",
                      "doublon_possible", "ecart_a_examiner"}
        for ligne in self.lignes:
            self.assertIn(ligne.categorie, categories)

    def test_references_des_trois_sources(self):
        ligne = self.par_cle["OP-0001"]
        self.assertEqual(ligne.categorie, "rapprochee")
        for source in ("plateforme", "portefeuille", "comptabilite"):
            self.assertTrue(ligne.references[source])

    def test_doublon_detecte_dans_la_comptabilite(self):
        doublons = [l for l in self.lignes if l.categorie == "doublon_possible"]
        self.assertTrue(doublons)
        for ligne in doublons:
            self.assertIn(",", ligne.references["comptabilite"])

    def test_ecart_de_montant_motive(self):
        ecarts = [l for l in self.lignes
                  if l.cle.startswith("ECA-")]
        self.assertEqual(len(ecarts), 30)
        for ligne in ecarts:
            self.assertEqual(ligne.categorie, "ecart_a_examiner")
            self.assertIn("divergents", ligne.motif)

    def test_orpheline_en_ecart(self):
        orphelines = [l for l in self.lignes if l.cle.startswith("ORP-")]
        self.assertEqual(len(orphelines), 30)
        for ligne in orphelines:
            self.assertEqual(ligne.categorie, "ecart_a_examiner")
            self.assertIn("uniquement", ligne.motif)

    def test_attentes_sans_justificatif(self):
        attentes = [l for l in self.lignes if l.cle.startswith("ATT-")]
        self.assertEqual(len(attentes), 60)
        for ligne in attentes:
            self.assertEqual(ligne.categorie, "attente_justificatif")

    def test_exceptions_comptent_tout_sauf_rapprochees(self):
        self.assertEqual(len(exceptions(self.lignes)), 150)


if __name__ == "__main__":
    unittest.main()
