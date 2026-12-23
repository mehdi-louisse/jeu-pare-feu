"""Les règles du pare-feu : toute la logique de décision, sans affichage."""
from dataclasses import dataclass
from ipaddress import ip_address, ip_network

AUTORISER = "AUTORISER"
BLOQUER = "BLOQUER"

TOUT = "*"                   # n'importe quel protocole ou port
TOUTES_LES_IP = "0.0.0.0/0"  # n'importe quelle adresse

# Les ports du jeu et le service qui se trouve derrière.
SERVICES = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    443: "HTTPS",
    445: "SMB",
    3306: "MySQL",
    3389: "RDP",
}


@dataclass
class Paquet:
    """Un paquet réseau qui veut atteindre le serveur."""
    source: str     # adresse IP de l'expéditeur
    protocole: str  # "TCP" ou "UDP"
    port: int       # port visé sur le serveur


@dataclass
class Regle:
    """Une ligne du pare-feu."""
    action: str
    protocole: str = TOUT
    port: int | str = TOUT
    source: str = TOUTES_LES_IP

    def correspond(self, paquet):
        """Vrai si le protocole, le port et l'adresse du paquet collent à la règle."""
        return (
            self.protocole in (TOUT, paquet.protocole)
            and self.port in (TOUT, paquet.port)
            and ip_address(paquet.source) in ip_network(self.source)
        )


def decider(regles, paquet):
    """Renvoie l'action à appliquer et le numéro de la règle utilisée.

    Comme dans un vrai pare-feu, on lit les règles de haut en bas et on
    s'arrête à la première qui correspond. Si aucune ne correspond, on bloque.
    """
    for numero, regle in enumerate(regles, start=1):
        if regle.correspond(paquet):
            return regle.action, numero
    return BLOQUER, len(regles) + 1
