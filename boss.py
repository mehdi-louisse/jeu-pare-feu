"""Le boss final : un cheval de Troie dessiné pixel par pixel."""
import pygame

TAILLE_PIXEL = 5

COULEURS = {
    "b": (84, 46, 30),     # bois sombre
    "m": (164, 100, 54),   # bois
    "c": (212, 148, 86),   # bois clair
    "r": (255, 60, 80),    # œil
    "n": (34, 26, 32),     # roue
    "g": (170, 170, 185),  # centre de la roue
}

# Chaque lettre est un pixel de la couleur ci-dessus, chaque point est vide.
DESSIN = (
    "..........b.......",
    ".........bmb......",
    "........cbmmbb....",
    "........cmmmmmb...",
    ".......ccmmrrmmb..",
    ".......cmmmrrmmmb.",
    ".......cmmmmmmmmb.",
    "......ccmmmmbbbb..",
    "......cmmmmb......",
    ".bbbbbcmmmmb......",
    "bmmmmmmmmmmb......",
    "bmcmmcmmcmmb......",
    "bmcmmcmmcmmb......",
    "bmmmmmmmmmmb......",
    ".bmb.....bmb......",
    ".bmb.....bmb......",
    "bbbbbbbbbbbbb.....",
    ".nnn.....nnn......",
    ".ngn.....ngn......",
    ".nnn.....nnn......",
)


def creer_cheval():
    """Transforme le dessin en image."""
    largeur, hauteur = len(DESSIN[0]), len(DESSIN)
    image = pygame.Surface((largeur * TAILLE_PIXEL, hauteur * TAILLE_PIXEL), pygame.SRCALPHA)
    for y, ligne in enumerate(DESSIN):
        for x, lettre in enumerate(ligne):
            if lettre in COULEURS:
                pixel = (x * TAILLE_PIXEL, y * TAILLE_PIXEL, TAILLE_PIXEL, TAILLE_PIXEL)
                image.fill(COULEURS[lettre], pixel)
    return image
