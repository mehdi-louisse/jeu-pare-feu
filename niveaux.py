"""Les niveaux : leurs règles, leur vitesse et les paquets qui arrivent."""
import random
from dataclasses import dataclass

from regles import AUTORISER, BLOQUER, SERVICES, TOUT, Paquet, Regle, decider

RESEAU_LOCAL = "192.168.1.0/24"
RESEAU_BANNI = "203.0.113.0/24"

# Débuts des adresses IP du jeu. Les trois dernières plages sont réservées aux
# exemples (RFC 5737) : elles n'appartiennent à personne.
DEBUTS_IP = ("192.168.1.", "192.0.2.", "198.51.100.", "203.0.113.")


@dataclass
class Niveau:
    nom: str
    consigne: list     # lignes affichées avant de commencer
    regles: list
    nb_paquets: int
    vitesse: int       # en pixels par seconde
    intervalle: float  # en secondes, entre deux paquets
    boss: bool = False  # True : décor rouge et boss final


HTTPS = Regle(AUTORISER, "TCP", 443)
HTTP = Regle(AUTORISER, "TCP", 80)
DNS = Regle(AUTORISER, "UDP", 53)
SSH_LOCAL = Regle(AUTORISER, "TCP", 22, RESEAU_LOCAL)
LISTE_NOIRE = Regle(BLOQUER, source=RESEAU_BANNI)
MYSQL_LOCAL = Regle(AUTORISER, "TCP", 3306, RESEAU_LOCAL)

NIVEAUX = [
    Niveau(
        nom="Le site web",
        consigne=[
            "Ton serveur héberge un site web.",
            "Laisse passer HTTPS (port 443) et HTTP (port 80), en TCP.",
            "Tout le reste doit être bloqué.",
        ],
        regles=[HTTPS, HTTP],
        nb_paquets=10, vitesse=110, intervalle=2.6,
    ),
    Niveau(
        nom="Les noms de domaine",
        consigne=[
            "Ton serveur répond maintenant aux requêtes DNS :",
            "il traduit un nom de site en adresse IP.",
            "Laisse passer le port 53 en UDP, mais pas en TCP.",
        ],
        regles=[HTTPS, HTTP, DNS],
        nb_paquets=12, vitesse=125, intervalle=2.2,
    ),
    Niveau(
        nom="L'accès administrateur",
        consigne=[
            "SSH (port 22) permet de contrôler le serveur à distance.",
            "Seul le réseau local 192.168.1.0/24 y a droit :",
            "les adresses qui commencent par 192.168.1.",
        ],
        regles=[HTTPS, HTTP, DNS, SSH_LOCAL],
        nb_paquets=14, vitesse=140, intervalle=1.9,
    ),
    Niveau(
        nom="La liste noire",
        consigne=[
            "Le réseau 203.0.113.0/24 t'attaque : bloque-le toujours,",
            "même s'il vise le site web. Sa règle est placée en premier,",
            "car la première règle qui correspond l'emporte.",
        ],
        regles=[LISTE_NOIRE, HTTPS, HTTP, DNS, SSH_LOCAL],
        nb_paquets=16, vitesse=160, intervalle=1.6,
    ),
    Niveau(
        nom="Le cheval de Troie",
        consigne=[
            "ERROR ! Un cheval de Troie cherche ta base de données.",
            "Protège MySQL : port 3306, en TCP.",
            "Seul le réseau local 192.168.1.0/24 y a droit.",
        ],
        regles=[LISTE_NOIRE, HTTPS, HTTP, DNS, SSH_LOCAL, MYSQL_LOCAL],
        nb_paquets=30, vitesse=250, intervalle=1.4, boss=True,
    ),
]


def creer_paquet(regles):
    """Crée un paquet au hasard, en équilibrant les cas.

    On choisit d'abord la règle qui devra s'appliquer (une fois sur deux, celle
    par défaut), puis on tire des paquets jusqu'à en trouver un qui convient.
    """
    defaut = len(regles) + 1
    numeros = list(range(1, defaut))
    voulu = random.choice(numeros + [defaut] * len(numeros))

    # Les ports des règles sortent plus souvent : ce sont eux qui font hésiter.
    ports = list(SERVICES) + [r.port for r in regles if r.port != TOUT] * 2
    while True:
        paquet = Paquet(
            source=random.choice(DEBUTS_IP) + str(random.randint(1, 254)),
            protocole=random.choice(("TCP", "UDP")),
            port=random.choice(ports),
        )
        if decider(regles, paquet)[1] == voulu:
            return paquet
