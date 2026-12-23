"""Le déroulement d'une partie : paquets, score et erreurs, sans affichage."""
from collections import Counter
from dataclasses import dataclass

from niveaux import NIVEAUX, creer_paquet
from regles import AUTORISER, Paquet, decider

X_DEPART = -190    # position d'un paquet qui apparaît, à gauche de l'écran
X_PARE_FEU = 540   # position à laquelle il touche le pare-feu

# Résultats possibles pour chaque paquet.
BON = "bon"
INTRUSION = "intrusion"  # une attaque autorisée (faux négatif)
CLIENT = "client"        # un paquet légitime bloqué (faux positif)
RETARD = "retard"        # aucun choix à temps

# Une intrusion coûte plus cher qu'un client bloqué.
DEGATS = {INTRUSION: 25, CLIENT: 10, RETARD: 15}


@dataclass
class Arrivant:
    """Un paquet et sa position sur le câble."""
    paquet: Paquet
    x: float = X_DEPART


@dataclass
class Verdict:
    """Ce qui s'est passé pour un paquet, pour que l'affichage puisse réagir."""
    resultat: str
    choix: str | None  # l'action du joueur, None s'il n'a rien fait
    attendu: str       # l'action correcte
    numero: int        # la règle qui s'appliquait
    points: int
    arrivant: Arrivant


class Partie:
    def __init__(self):
        self.recommencer()
        self.ecran = "accueil"  # puis "consigne", "jeu", "perdu" ou "gagne"

    def recommencer(self):
        self.score = 0
        self.serie = 0          # bonnes réponses d'affilée
        self.integrite = 100    # santé du serveur, en pourcentage
        self.bilan = Counter()  # nombre de paquets pour chaque résultat
        self.verdicts = []      # lus puis vidés par l'affichage
        self.charger_niveau(0)

    def charger_niveau(self, indice):
        self.indice = indice
        self.niveau = NIVEAUX[indice]
        self.file = []          # les paquets en route, le plus proche d'abord
        self.a_envoyer = self.niveau.nb_paquets
        self.attente = 0        # temps avant le prochain paquet
        self.repos = 1.2        # petite pause à la fin du niveau
        self.ecran = "consigne"

    @property
    def multiplicateur(self):
        """x1, puis x2 après 5 bonnes réponses d'affilée, jusqu'à x4."""
        return min(1 + self.serie // 5, 4)

    def continuer(self):
        """Touche Espace : passe à l'écran suivant."""
        if self.ecran == "accueil":
            self.ecran = "consigne"
        elif self.ecran == "consigne":
            self.ecran = "jeu"
        elif self.ecran in ("perdu", "gagne"):
            self.recommencer()

    def choisir(self, action):
        """Le joueur autorise ou bloque le premier paquet de la file."""
        if self.ecran == "jeu" and self.file and self.file[0].x >= 0:
            self.juger(action)

    def avancer(self, dt):
        """Fait avancer la partie de dt secondes."""
        if self.ecran != "jeu":
            return

        self.attente -= dt
        if self.a_envoyer and self.attente <= 0:
            self.file.append(Arrivant(creer_paquet(self.niveau.regles)))
            self.a_envoyer -= 1
            self.attente = self.niveau.intervalle

        for arrivant in self.file:
            arrivant.x += self.niveau.vitesse * dt
        if self.file and self.file[0].x >= X_PARE_FEU:
            self.juger(None)

        if not self.file and not self.a_envoyer:
            self.repos -= dt
            if self.repos <= 0:
                self.finir_niveau()

    def juger(self, choix):
        """Compare le choix du joueur à la décision du pare-feu."""
        arrivant = self.file.pop(0)
        attendu, numero = decider(self.niveau.regles, arrivant.paquet)

        if choix == attendu:
            resultat = BON
        elif choix is None:
            resultat = RETARD
        elif choix == AUTORISER:
            resultat = INTRUSION
        else:
            resultat = CLIENT

        points = 0
        if resultat == BON:
            points = 10 * self.multiplicateur
            self.serie += 1
        else:
            self.serie = 0
            self.integrite = max(0, self.integrite - DEGATS[resultat])
        self.score += points
        self.bilan[resultat] += 1
        self.verdicts.append(Verdict(resultat, choix, attendu, numero, points, arrivant))

        if self.integrite == 0:
            self.ecran = "perdu"

    def finir_niveau(self):
        if self.indice + 1 == len(NIVEAUX):
            self.ecran = "gagne"
        else:
            self.integrite = min(100, self.integrite + 20)
            self.charger_niveau(self.indice + 1)
