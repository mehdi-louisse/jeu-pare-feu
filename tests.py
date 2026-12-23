"""Tests automatiques du jeu. Pour les lancer : python -m unittest tests"""
import unittest

from niveaux import DNS, HTTP, HTTPS, LISTE_NOIRE, NIVEAUX, SSH_LOCAL, creer_paquet
from partie import BON, CLIENT, INTRUSION, Partie
from regles import AUTORISER, BLOQUER, Paquet, decider


class TestRegles(unittest.TestCase):
    def test_https_est_autorise(self):
        paquet = Paquet("198.51.100.7", "TCP", 443)
        self.assertEqual(decider([HTTPS, HTTP], paquet), (AUTORISER, 1))

    def test_sans_regle_on_bloque(self):
        paquet = Paquet("198.51.100.7", "TCP", 23)
        self.assertEqual(decider([HTTPS, HTTP], paquet), (BLOQUER, 3))

    def test_le_protocole_compte(self):
        self.assertEqual(decider([DNS], Paquet("192.0.2.5", "UDP", 53))[0], AUTORISER)
        self.assertEqual(decider([DNS], Paquet("192.0.2.5", "TCP", 53))[0], BLOQUER)

    def test_ssh_est_reserve_au_reseau_local(self):
        self.assertEqual(decider([SSH_LOCAL], Paquet("192.168.1.20", "TCP", 22))[0], AUTORISER)
        self.assertEqual(decider([SSH_LOCAL], Paquet("192.0.2.20", "TCP", 22))[0], BLOQUER)

    def test_la_premiere_regle_l_emporte(self):
        paquet = Paquet("203.0.113.9", "TCP", 443)
        self.assertEqual(decider([LISTE_NOIRE, HTTPS], paquet), (BLOQUER, 1))
        self.assertEqual(decider([HTTPS, LISTE_NOIRE], paquet), (AUTORISER, 1))


class TestNiveaux(unittest.TestCase):
    def test_chaque_regle_finit_par_servir(self):
        for niveau in NIVEAUX:
            vues = {decider(niveau.regles, creer_paquet(niveau.regles))[1] for _ in range(500)}
            self.assertEqual(vues, set(range(1, len(niveau.regles) + 2)), niveau.nom)


class TestPartie(unittest.TestCase):
    def jouer(self, strategie):
        """Joue une partie entière avec un joueur automatique."""
        partie = Partie()
        while partie.ecran not in ("gagne", "perdu"):
            if partie.ecran != "jeu":
                partie.continuer()
            partie.avancer(0.05)
            if partie.file:
                strategie(partie)
        return partie

    def test_un_joueur_parfait_gagne(self):
        partie = self.jouer(
            lambda p: p.choisir(decider(p.niveau.regles, p.file[0].paquet)[0])
        )
        self.assertEqual(partie.ecran, "gagne")
        self.assertEqual(partie.integrite, 100)
        self.assertEqual(partie.bilan[BON], sum(n.nb_paquets for n in NIVEAUX))

    def test_tout_autoriser_fait_perdre(self):
        partie = self.jouer(lambda p: p.choisir(AUTORISER))
        self.assertEqual(partie.ecran, "perdu")
        self.assertGreater(partie.bilan[INTRUSION], 0)

    def test_tout_bloquer_fait_perdre(self):
        partie = self.jouer(lambda p: p.choisir(BLOQUER))
        self.assertEqual(partie.ecran, "perdu")
        self.assertGreater(partie.bilan[CLIENT], 0)

    def test_ne_rien_faire_fait_perdre(self):
        self.assertEqual(self.jouer(lambda p: None).ecran, "perdu")


if __name__ == "__main__":
    unittest.main()
