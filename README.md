# Pare-feu

Petit jeu d'arcade en Python (Pygame) où l'on joue le rôle d'un pare-feu : des paquets arrivent sur le serveur, il faut décider vite s'ils passent ou s'ils se font bloquer.

<p>
  <img src="captures/liste-noire.png" alt="Niveau 4 : paquet en approche et tableau des règles" width="49%">
  <img src="captures/boss-final.png" alt="Boss final : le cheval de Troie" width="49%">
</p>

## Comment on joue

Chaque paquet affiche son protocole, son port et son IP source. Les règles s'appliquent **de haut en bas** : la première qui matche gagne, et si rien ne correspond on bloque par défaut.

- Laisser passer une attaque : **-25 %** d'intégrité
- Trop lent : **-15 %**
- Bloquer un vrai client : **-10 %**
- À 0 %, c'est perdu.

Progression sur 5 niveaux :
1. **Le site web** — HTTP et HTTPS (TCP)
2. **Les noms de domaine** — DNS (UDP uniquement)
3. **L'accès admin** — SSH réservé au réseau local
4. **La liste noire** — un réseau complet banni en haut de la table
5. **Boss final (cheval de Troie)** — MySQL réservé au réseau local

## Lancer le projet

Prérequis : Python 3.10+ (dev/testé sous 3.13).

```bash
pip install -r requirements.txt
python jeu.py

```

Touches : `→` autoriser, `←` bloquer, `Espace` écran suivant, `Échap` quitter. Les boutons cliquables à l'écran fonctionnent aussi à la souris.

## Structure rapide

* `regles.py` — modèles de paquets/règles et logique de filtrage (`ipaddress`, `dataclass`)
* `niveaux.py` — définition des règles, vitesses et génération des vagues
* `partie.py` — score, intégrité, victoire/défaite
* `affichage.py` — rendu Pygame et effets
* `boss.py` — sprite du cheval de Troie dessiné pixel par pixel
* `jeu.py` — boucle principale et gestion clavier/souris
* `tests.py` — tests unitaires (`unittest`)

Pour lancer les 10 tests (logique + parties simulées sans ouvrir de fenêtre) :

```bash
python -m unittest tests

```

## Notes


Projet perso (décembre 2026). L'objectif était de mêler Pygame et notions de base en filtrage réseau tout en gardant la logique séparée de l'affichage pour pouvoir la tester facilement. Design du README et du jeu faits avec Claude.

```

```
