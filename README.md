# Pare-feu

Jeu d'arcade sur la sécurité réseau, écrit en Python (Pygame).

Des paquets réseau foncent vers votre serveur, et vous êtes le pare-feu : comparez chacun au tableau de règles, laissez passer les bons et bloquez les autres.

<p>
  <img src="captures/liste-noire.png" alt="Niveau 4 : un paquet arrive, le tableau de règles est en bas" width="49%">
  <img src="captures/boss-final.png" alt="Le boss final : un cheval de Troie et sa barre de vie, dans un décor rouge" width="49%">
</p>

## But du jeu

- Chaque paquet affiche son protocole, le port visé et son adresse IP d'origine.
- Les règles se lisent de haut en bas : la première qui correspond au paquet décide. Si aucune ne correspond, le paquet est bloqué.
- Autoriser une attaque coûte 25 % de l'intégrité du serveur, répondre trop tard 15 %, bloquer un vrai client 10 %. À 0 %, la partie est perdue.

| Niveau | Nouveauté |
| --- | --- |
| 1. Le site web | HTTP et HTTPS, en TCP |
| 2. Les noms de domaine | DNS, en UDP seulement |
| 3. L'accès administrateur | SSH, réservé au réseau local |
| 4. La liste noire | Un réseau entier banni, par une règle placée en premier |
| 5. Boss final : le cheval de Troie | MySQL, réservé au réseau local |

## Lancer le jeu

Il faut Python 3.10 ou plus récent (testé avec Python 3.13). Dans le dossier du projet :

```
pip install -r requirements.txt
python jeu.py
```

## Commandes

| Touche | Effet |
| --- | --- |
| `→` | Autoriser le paquet éclairé |
| `←` | Le bloquer |
| `Espace` | Passer à l'écran suivant |
| `Échap` | Quitter |

Les deux boutons à l'écran marchent aussi à la souris.

## Organisation du code

| Fichier | Rôle |
| --- | --- |
| `regles.py` | Les paquets, les règles et la décision du pare-feu |
| `niveaux.py` | Les règles et la vitesse de chaque niveau, la création des paquets |
| `partie.py` | Le score, les erreurs, la victoire et la défaite |
| `affichage.py` | Les dessins et les effets, avec Pygame |
| `boss.py` | Le cheval de Troie, dessiné pixel par pixel |
| `jeu.py` | La fenêtre, le clavier, la souris et la boucle principale |
| `tests.py` | Les tests automatiques |

Notions utilisées : protocoles TCP et UDP, ports, sous-réseaux (module `ipaddress`), classes (`dataclass`), séparation entre la logique et l'affichage, tests unitaires.

## Tests

```
python -m unittest tests
```

Les 10 tests vérifient les règles et font jouer des parties entières à un joueur automatique, sans ouvrir de fenêtre.

## Limites

Ce pare-feu juge chaque paquet séparément (filtrage sans état). Un vrai pare-feu comme pfSense suit aussi les connexions déjà ouvertes.

Les adresses IP publiques du jeu viennent de plages réservées aux exemples (RFC 5737).

## Contexte

Projet personnel, réalisé en décembre 2026 avec l'aide d'une IA (Claude). J'ai choisi le thème et conçu le boss final : sa règle, sa difficulté et son décor.
