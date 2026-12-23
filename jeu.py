"""Pare-feu : protège ton serveur en triant les paquets réseau qui arrivent.

Pour jouer : python jeu.py
"""
import pygame

from affichage import BOUTONS, HAUTEUR, LARGEUR, Affichage
from partie import Partie
from regles import AUTORISER, BLOQUER

TOUCHES = {pygame.K_LEFT: BLOQUER, pygame.K_RIGHT: AUTORISER}


def cliquer(partie, position):
    """Un bouton pendant le jeu, n'importe où sur les autres écrans."""
    if partie.ecran != "jeu":
        partie.continuer()
        return
    for action, cadre in BOUTONS.items():
        if cadre.collidepoint(position):
            partie.choisir(action)


def main():
    pygame.init()
    fenetre = pygame.display.set_mode((LARGEUR, HAUTEUR), pygame.SCALED | pygame.RESIZABLE)
    pygame.display.set_caption("Pare-feu")
    horloge = pygame.time.Clock()
    partie = Partie()
    affichage = Affichage(fenetre)

    en_marche = True
    while en_marche:
        # Temps écoulé depuis l'image précédente : le jeu va à la même vitesse
        # sur tous les ordinateurs.
        dt = min(horloge.tick(60) / 1000, 0.05)

        for evenement in pygame.event.get():
            if evenement.type == pygame.QUIT:
                en_marche = False
            elif evenement.type == pygame.MOUSEBUTTONDOWN:
                cliquer(partie, evenement.pos)
            elif evenement.type == pygame.KEYDOWN:
                if evenement.key == pygame.K_ESCAPE:
                    en_marche = False
                elif evenement.key == pygame.K_SPACE:
                    partie.continuer()
                elif evenement.key in TOUCHES:
                    partie.choisir(TOUCHES[evenement.key])

        partie.avancer(dt)
        affichage.afficher(partie, dt)

    pygame.quit()


if __name__ == "__main__":
    main()
