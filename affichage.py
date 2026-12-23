"""L'affichage du jeu avec Pygame. Aucune règle du jeu n'est décidée ici."""
import math
import random
from dataclasses import dataclass
from functools import lru_cache

import pygame

from boss import creer_cheval
from niveaux import NIVEAUX
from partie import BON, CLIENT, INTRUSION, RETARD, X_PARE_FEU
from regles import AUTORISER, BLOQUER, SERVICES, TOUT, TOUTES_LES_IP, Regle

LARGEUR, HAUTEUR = 1000, 640
CARTE_L, CARTE_H = 190, 88          # taille d'un paquet à l'écran
Y_CABLE = 212                       # hauteur du câble
X_MUR = X_PARE_FEU + CARTE_L        # bord gauche du pare-feu
COLONNES = (44, 84, 200, 312, 446)  # colonnes du tableau des règles

BOUTONS = {
    BLOQUER: pygame.Rect(676, 384, 145, 132),
    AUTORISER: pygame.Rect(831, 384, 145, 132),
}

# Couleurs (rouge, vert, bleu)
FONCE = (10, 14, 28)
BLANC = (228, 236, 252)
GRIS = (140, 156, 192)
BLEU = (72, 190, 255)
VIOLET = (182, 138, 255)
VERT = (70, 220, 150)
ROUGE = (255, 92, 112)
ORANGE = (255, 178, 80)


@dataclass
class Palette:
    """Les couleurs du décor. Celles des règles et des paquets ne changent pas."""
    haut: tuple     # haut du dégradé
    bas: tuple      # bas du dégradé
    panneau: tuple  # fond des cadres
    ligne: tuple    # bords et quadrillage
    accent: tuple   # lueurs et titres


PALETTE_NORMALE = Palette((16, 23, 46), (8, 10, 20), (22, 30, 54), (48, 62, 100), BLEU)
PALETTE_BOSS = Palette((78, 10, 26), (18, 4, 10), (46, 14, 26), (122, 44, 62), ROUGE)


@dataclass
class Debris:
    """Un petit morceau de ce qui vient d'être détruit."""
    x: float
    y: float
    vx: float
    vy: float
    vie: float  # secondes restantes
    couleur: tuple


@lru_cache
def police(taille, gras):
    return pygame.font.SysFont("consolas,menlo,dejavusansmono", taille, bold=gras)


def ecrire(surface, texte, x, y, taille=16, couleur=BLANC, gras=False, ancre="topleft"):
    """Écrit un texte et renvoie la position de son bord droit."""
    image = police(taille, gras).render(texte, True, couleur)
    cadre = image.get_rect(**{ancre: (x, y)})
    surface.blit(image, cadre)
    return cadre.right


@lru_cache
def halo(rayon, couleur):
    """Une lueur ronde, plus forte au centre."""
    image = pygame.Surface((2 * rayon, 2 * rayon))
    for r in range(rayon, 0, -2):
        force = 0.55 * (1 - r / rayon) ** 2
        pygame.draw.circle(image, [int(c * force) for c in couleur], (rayon, rayon), r)
    return image


def creer_fond(palette):
    """Un dégradé sombre avec un quadrillage derrière le câble."""
    fond = pygame.Surface((LARGEUR, HAUTEUR))
    for y in range(HAUTEUR):
        t = y / HAUTEUR
        couleur = [int(h + (b - h) * t) for h, b in zip(palette.haut, palette.bas)]
        pygame.draw.line(fond, couleur, (0, y), (LARGEUR, y))
    grille = [c // 2 for c in palette.ligne]
    for x in range(0, LARGEUR, 40):
        pygame.draw.line(fond, grille, (x, 60), (x, 370))
    for y in range(60, 372, 31):
        pygame.draw.line(fond, grille, (0, y), (LARGEUR, y))
    return fond


def creer_mur():
    """Le mur de briques, avec une ouverture au milieu pour le câble."""
    mur = pygame.Surface((44, 234), pygame.SRCALPHA)
    for rang in range(18):
        if 5 <= rang < 13:
            continue
        for colonne in range(3):
            x = colonne * 22 - (11 if rang % 2 else 0)
            nuance = random.randint(-18, 18)
            couleur = (206 + nuance, 88 + nuance, 62 + nuance // 2)
            pygame.draw.rect(mur, couleur, (x, rang * 13, 20, 11), border_radius=2)
    return mur


def creer_alerte():
    """Un voile rouge sur les bords de l'écran, qui clignote pendant le boss."""
    voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
    for i in range(80):
        cadre = (i, i, LARGEUR - 2 * i, HAUTEUR - 2 * i)
        pygame.draw.rect(voile, (255, 30, 50, 112 - 7 * i // 5), cadre, 1)
    return voile


class Affichage:
    def __init__(self, fenetre):
        self.fenetre = fenetre
        self.scene = pygame.Surface((LARGEUR, HAUTEUR))
        self.palette = PALETTE_NORMALE
        self.fond = creer_fond(PALETTE_NORMALE)
        self.fond_boss = creer_fond(PALETTE_BOSS)
        self.alerte = creer_alerte()
        self.mur = creer_mur()
        self.cheval = creer_cheval()
        self.cheval_debout = False
        self.temps = 0
        self.sortants = []     # paquets autorisés, en route vers le serveur
        self.debris = []       # morceaux de ce qui est détruit
        self.message = ""      # explication du dernier verdict
        self.couleur = BLEU    # sa couleur
        self.regle_active = 0  # la règle à surligner
        self.duree = 0         # temps restant pour ce message
        self.secousse = 0      # temps restant pour le tremblement

    def afficher(self, partie, dt):
        """Dessine une image complète du jeu."""
        self.temps += dt
        for verdict in partie.verdicts:
            self.reagir(verdict)
        partie.verdicts.clear()
        self.animer(dt)
        if partie.ecran == "consigne":
            self.duree = 0  # nouveau niveau : on oublie le dernier message

        boss = partie.niveau.boss and partie.ecran != "gagne"
        self.palette = PALETTE_BOSS if boss else PALETTE_NORMALE
        self.scene.blit(self.fond_boss if boss else self.fond, (0, 0))
        self.dessiner_cable()
        if boss:
            self.dessiner_boss(partie)
        else:
            ecrire(self.scene, "TRAFIC ENTRANT", 24, 76, 14, GRIS)
        self.dessiner_paquets(partie.file)
        self.dessiner_pare_feu()
        self.dessiner_serveur(partie.integrite)
        self.dessiner_bandeau(partie)
        self.dessiner_regles(partie.niveau.regles)
        self.dessiner_boutons()
        if boss:
            self.alerte.set_alpha(int(130 + 110 * math.sin(self.temps * 5)))
            self.scene.blit(self.alerte, (0, 0))
        if partie.ecran == "jeu":
            self.dessiner_message()
        else:
            self.dessiner_dialogue(partie)

        decalage = random.randint(-5, 5) if self.secousse > 0 else 0
        self.fenetre.blit(self.scene, (decalage, 0))
        pygame.display.flip()

    # --- Effets ---

    def reagir(self, verdict):
        """Lance le message et les effets qui correspondent à un verdict."""
        numero = verdict.numero
        self.message, self.couleur = {
            BON: (f"Bien vu : c'est la règle {numero}.  +{verdict.points}", VERT),
            INTRUSION: (f"Intrusion ! La règle {numero} bloque ce paquet.", ROUGE),
            CLIENT: (f"Client bloqué ! La règle {numero} autorise ce paquet.", ROUGE),
            RETARD: (f"Trop tard ! Il fallait {verdict.attendu.lower()} (règle {numero}).", ORANGE),
        }[verdict.resultat]
        self.regle_active = numero
        self.duree = 2.2
        if verdict.resultat != BON:
            self.secousse = 0.25

        if verdict.choix == AUTORISER:
            self.sortants.append(verdict.arrivant)
        else:
            self.casser((verdict.arrivant.x, Y_CABLE - CARTE_H // 2, CARTE_L, CARTE_H), self.couleur, 45)

    def casser(self, cadre, couleur, nombre):
        """Fait voler en éclats ce qui se trouve dans ce cadre."""
        x, y, largeur, hauteur = cadre
        for _ in range(nombre):
            self.debris.append(Debris(
                x=x + random.uniform(0, largeur),
                y=y + random.uniform(0, hauteur),
                vx=random.uniform(-160, 160),
                vy=random.uniform(-220, 60),
                vie=random.uniform(0.3, 0.8),
                couleur=couleur,
            ))

    def animer(self, dt):
        self.duree -= dt
        self.secousse -= dt
        for arrivant in self.sortants:
            arrivant.x += 1100 * dt
        self.sortants = [a for a in self.sortants if a.x < 900]
        for morceau in self.debris:
            morceau.x += morceau.vx * dt
            morceau.y += morceau.vy * dt
            morceau.vy += 600 * dt  # gravité
            morceau.vie -= dt
        self.debris = [m for m in self.debris if m.vie > 0]

    # --- Décor ---

    def eclairer(self, x, y, rayon, couleur):
        self.scene.blit(halo(rayon, couleur), (x - rayon, y - rayon), special_flags=pygame.BLEND_RGB_ADD)

    def dessiner_cadre(self, cadre, bord=None):
        pygame.draw.rect(self.scene, self.palette.panneau, cadre, border_radius=10)
        pygame.draw.rect(self.scene, bord or self.palette.ligne, cadre, 2, border_radius=10)

    def dessiner_cable(self):
        eclat = [int(c * 0.75) for c in self.palette.accent]
        for y in (Y_CABLE - 26, Y_CABLE, Y_CABLE + 26):
            pygame.draw.line(self.scene, self.palette.ligne, (0, y), (850, y), 2)
            for x in range(int(self.temps * 90) % 70 - 70, 850, 70):
                pygame.draw.line(self.scene, eclat, (x, y), (x + 14, y), 2)

    def dessiner_boss(self, partie):
        """Le cheval de Troie. Sa vie baisse à chaque paquet traité."""
        vie = (partie.a_envoyer + len(partie.file)) / partie.niveau.nb_paquets
        if vie > 0 or partie.ecran == "perdu":
            self.cheval_debout = True
            y = 63 + int(3 * math.sin(self.temps * 5))
            self.eclairer(75, y + 40, 110, ROUGE)
            self.scene.blit(self.cheval, (22, y))
        elif self.cheval_debout:
            self.cheval_debout = False
            self.casser((22, 63, 90, 100), (212, 148, 86), 150)
            self.message, self.couleur, self.duree = "Boss vaincu !", VERT, 2.2
        if partie.ecran == "jeu":
            ecrire(self.scene, "BOSS FINAL", 130, 82, 20, ROUGE, gras=True)
            pygame.draw.rect(self.scene, self.palette.ligne, (130, 110, 260, 12), border_radius=6)
            pygame.draw.rect(self.scene, ROUGE, (130, 110, int(260 * vie), 12), border_radius=6)

    def dessiner_pare_feu(self):
        couleur = self.couleur if self.duree > 0 else self.palette.accent
        self.eclairer(X_MUR + 22, Y_CABLE, 110, couleur)
        self.scene.blit(self.mur, (X_MUR, Y_CABLE - 117))
        for y in (Y_CABLE - 54, Y_CABLE + 50):
            pygame.draw.rect(self.scene, couleur, (X_MUR - 4, y, 52, 4), border_radius=2)
        ecrire(self.scene, "PARE-FEU", X_MUR + 22, 72, 14, GRIS, ancre="midtop")

    def dessiner_serveur(self, integrite):
        couleur = VERT if integrite > 60 else ORANGE if integrite > 30 else ROUGE
        self.eclairer(906, Y_CABLE, 120, couleur)
        baie = pygame.Rect(846, 104, 120, 184)
        self.dessiner_cadre(baie)
        for i in range(5):
            tiroir = pygame.Rect(856, 113 + i * 34, 100, 28)
            pygame.draw.rect(self.scene, FONCE, tiroir, border_radius=4)
            pygame.draw.line(self.scene, self.palette.ligne, (866, tiroir.centery), (906, tiroir.centery), 3)
            for j in range(3):
                allumee = (int(self.temps * 5) + i * 2 + j * 3) % 5 > 1
                teinte = couleur if allumee else self.palette.ligne
                pygame.draw.circle(self.scene, teinte, (918 + j * 13, tiroir.centery), 4)
        ecrire(self.scene, "TON SERVEUR", 906, 72, 14, GRIS, ancre="midtop")
        ecrire(self.scene, f"Intégrité {integrite} %", 906, 300, 14, BLANC, ancre="midtop")
        pygame.draw.rect(self.scene, self.palette.ligne, (846, 324, 120, 8), border_radius=4)
        pygame.draw.rect(self.scene, couleur, (846, 324, int(1.2 * integrite), 8), border_radius=4)

    # --- Paquets ---

    def dessiner_paquets(self, file):
        for arrivant in file[1:]:
            self.dessiner_paquet(arrivant, self.palette.ligne)
        if file:  # le prochain paquet à traiter est éclairé
            self.eclairer(int(file[0].x) + CARTE_L // 2, Y_CABLE, 140, self.palette.accent)
            self.dessiner_paquet(file[0], BLANC)

        # Un paquet autorisé disparaît derrière le serveur.
        self.scene.set_clip((0, 0, 900, HAUTEUR))
        for arrivant in self.sortants:
            self.dessiner_paquet(arrivant, self.couleur)
        self.scene.set_clip(None)

        for morceau in self.debris:
            pygame.draw.rect(self.scene, morceau.couleur, (morceau.x, morceau.y, 7, 7))

    def dessiner_paquet(self, arrivant, bord):
        paquet = arrivant.paquet
        cadre = pygame.Rect(int(arrivant.x), Y_CABLE - CARTE_H // 2, CARTE_L, CARTE_H)
        self.dessiner_cadre(cadre)
        bande = pygame.Rect(cadre.x, cadre.y, 50, CARTE_H)
        couleur = BLEU if paquet.protocole == "TCP" else VIOLET
        pygame.draw.rect(self.scene, couleur, bande, border_top_left_radius=10, border_bottom_left_radius=10)
        ecrire(self.scene, paquet.protocole, *bande.center, 19, FONCE, gras=True, ancre="center")
        fin = ecrire(self.scene, str(paquet.port), cadre.x + 61, cadre.y + 14, 27, gras=True)
        ecrire(self.scene, SERVICES.get(paquet.port, ""), fin + 8, cadre.y + 24, 15, GRIS)
        ecrire(self.scene, paquet.source, cadre.x + 61, cadre.y + 55, 15)
        pygame.draw.rect(self.scene, bord, cadre, 2, border_radius=10)

    # --- Informations ---

    def dessiner_bandeau(self, partie):
        pygame.draw.rect(self.scene, self.palette.panneau, (0, 0, LARGEUR, 54))
        ecrire(self.scene, "PARE-FEU", 24, 15, 24, gras=True)
        titre = f"Niveau {partie.indice + 1}/{len(NIVEAUX)} : {partie.niveau.nom}"
        ecrire(self.scene, titre, 170, 20, 17, GRIS)
        ecrire(self.scene, f"Bonus x{partie.multiplicateur}", 800, 20, 17, ORANGE, ancre="topright")
        ecrire(self.scene, f"Score {partie.score}", 976, 16, 22, gras=True, ancre="topright")

        # Avancement du niveau
        restants = partie.a_envoyer + len(partie.file)
        fait = 1 - restants / partie.niveau.nb_paquets
        pygame.draw.rect(self.scene, self.palette.ligne, (0, 54, LARGEUR, 4))
        pygame.draw.rect(self.scene, self.palette.accent, (0, 54, int(LARGEUR * fait), 4))

    def dessiner_regles(self, regles):
        self.dessiner_cadre(pygame.Rect(24, 384, 630, 236))
        for x, titre in zip(COLONNES, ("N°", "ACTION", "PROTOCOLE", "PORT", "SOURCE")):
            ecrire(self.scene, titre, x, 396, 13, GRIS)

        par_defaut = Regle(BLOQUER)
        for numero, regle in enumerate(regles + [par_defaut], start=1):
            y = 420 + (numero - 1) * 28
            if self.duree > 0 and numero == self.regle_active:
                fond = [c // 4 for c in self.couleur]
                pygame.draw.rect(self.scene, fond, (32, y - 4, 614, 27), border_radius=6)
                pygame.draw.rect(self.scene, self.couleur, (32, y - 4, 614, 27), 1, border_radius=6)
            port = "tous" if regle.port == TOUT else f"{regle.port} {SERVICES.get(regle.port, '')}"
            source = "toutes" if regle.source == TOUTES_LES_IP else regle.source
            if regle is par_defaut:
                source += " (par défaut)"
            valeurs = (str(numero), regle.action, regle.protocole.replace(TOUT, "tous"), port, source)
            for x, valeur in zip(COLONNES, valeurs):
                couleur = {AUTORISER: VERT, BLOQUER: ROUGE}.get(valeur, BLANC)
                ecrire(self.scene, valeur, x, y, 16, couleur)

    def dessiner_boutons(self):
        for action, cadre in BOUTONS.items():
            couleur, sens = (VERT, 1) if action == AUTORISER else (ROUGE, -1)
            self.dessiner_cadre(cadre, couleur)
            x, y = cadre.centerx, cadre.y + 50
            pygame.draw.line(self.scene, couleur, (x - 28 * sens, y), (x + 8 * sens, y), 9)
            pointe = [(x + 30 * sens, y), (x + 6 * sens, y - 20), (x + 6 * sens, y + 20)]
            pygame.draw.polygon(self.scene, couleur, pointe)
            ecrire(self.scene, action, x, cadre.y + 92, 18, gras=True, ancre="midtop")
        for i, ligne in enumerate((
            "Les règles se lisent de haut en bas :",
            "la première qui correspond au paquet",
            "décide. Aucune ? Il est bloqué.",
        )):
            ecrire(self.scene, ligne, 680, 534 + i * 22, 14, GRIS)

    def dessiner_message(self):
        if self.duree > 0:
            ecrire(self.scene, self.message, X_MUR // 2, 318, 19, self.couleur, gras=True, ancre="midtop")

    def dessiner_dialogue(self, partie):
        """La fenêtre des écrans d'accueil, de consigne et de fin."""
        couleur = self.palette.accent
        if partie.ecran == "accueil":
            titre = "PARE-FEU"
            lignes = [
                "Des paquets réseau foncent vers ton serveur.",
                "Compare chacun aux règles du tableau :",
                "flèche droite pour l'autoriser, flèche gauche pour le bloquer.",
            ]
            invite = "Espace pour commencer"
        elif partie.ecran == "consigne":
            debut = "BOSS FINAL" if partie.niveau.boss else f"Niveau {partie.indice + 1}"
            titre = f"{debut} : {partie.niveau.nom}"
            lignes = partie.niveau.consigne
            invite = "Espace pour lancer le niveau"
        else:
            bilan = partie.bilan
            gagne = partie.ecran == "gagne"
            titre, couleur = ("Réseau protégé !", VERT) if gagne else ("Serveur compromis", ROUGE)
            lignes = [
                f"Score : {partie.score}",
                f"Paquets bien triés : {bilan[BON]} sur {bilan.total()}",
                f"Intrusions : {bilan[INTRUSION]}   Clients bloqués : {bilan[CLIENT]}   Retards : {bilan[RETARD]}",
            ]
            invite = "Espace pour rejouer"

        cadre = pygame.Rect(170, 86, 660, 262)
        self.eclairer(*cadre.center, 330, couleur)
        self.dessiner_cadre(cadre, couleur)
        ecrire(self.scene, titre, 500, 112, 32, couleur, gras=True, ancre="midtop")
        for i, ligne in enumerate(lignes):
            ecrire(self.scene, ligne, 500, 176 + i * 30, 18, ancre="midtop")
        if self.temps % 1.2 < 0.8:  # clignote
            ecrire(self.scene, invite, 500, 300, 18, ORANGE, gras=True, ancre="midtop")
