# Capycalypse
 
Jeu d'arcade endless runner en Python / Pygame où un capybara équipé d'un jetpack tente de survivre en volant à travers les obstacles.
 
> **Version actuelle : Release `sprint-2` — *Un vrai jeu***
 
---
 
## Fonctionnalités
 
### Sprint 2 — Un vrai jeu
 
- **Intro** : une scène raconte l'histoire au premier lancement d'une partie (passable avec `ESPACE`).
- **Pièces** : groupes de pièces à ramasser, en ligne ou en vague.
- **Score** : distance en mètres et nombre de pièces affichés pendant la partie.
- **6 obstacles** : oiseau, missile, météorite, bombe atomique, laser et drone laser.
- **Difficulté progressive** : la vitesse augmente, les obstacles se rapprochent et les plus difficiles se débloquent selon la distance.
- **Écran de fin** : score, pièces, record, et choix *Rejouer*, *Menu* ou *Quitter*.
- **Sauvegarde** : meilleur score et total des pièces gardés dans `save.json`, visibles depuis le menu.
- **Graphismes** : sprites animés en pixel art.
 
### Sprint 1 — Le capybara vole
 
- **Fenêtre et boucle de jeu** : `1280×720` à `60 FPS`, avec gestion de scènes.
- **Menu principal** : navigation au clavier.
- **Physique du capybara** : gravité, poussée vers le haut et maintien dans les limites de l'écran.
- **Décor** : défilement infini en arrière-plan.
- **Collisions** : obstacles générés au hasard avec un écart garanti, et détection de collision AABB.
 
### En préparation (Sprint 3)
 
- **Objets à effet** : la logique du bouclier est déjà codée, mais il n'apparaît pas encore en jeu.
 
---
 
## Contrôles
 
| Écran | Touche / Action | Effet |
| :--- | :--- | :--- |
| **Menu et écran de fin** | `↑` / `↓` | Naviguer entre les options |
| **Menu et écran de fin** | `ENTRÉE` ou `ESPACE` | Valider l'option sélectionnée |
| **Meilleur score** | `ENTRÉE`, `ESPACE` ou `ÉCHAP` | Revenir au menu |
| **Intro** | `ESPACE` | Passer l'intro |
| **En jeu** | `ESPACE` ou `Clic gauche` (maintenir) | Activer le jetpack (monter) |
| **En jeu** | Relâcher | Laisser le capybara descendre |
| **Écran de fin** | `R` | Rejouer |
| **Écran de fin** | `ÉCHAP` | Revenir au menu |
| **Fenêtre** | Croix (`×`) ou *Quitter* | Fermer le jeu proprement |
 
---
 
## Installation
 
### Prérequis
- **Python 3.13** (installé depuis [python.org](https://www.python.org/) avec *« Add python.exe to PATH »* coché)
- `git`
 
### Étapes
1. Cloner le dépôt et ouvrir un terminal dans le dossier du projet :
 
```bash
git clone https://github.com/Joetyson1403/Capycalypse.git
cd Capycalypse
```
 
2. Créer et activer l'environnement virtuel, puis installer les dépendances :
 
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
 
> Sous PowerShell, si `activate` est bloqué, exécuter une fois :
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
 
3. Vérifier l'installation de `pygame` :
 
```bash
python -c "import pygame; print(pygame.version.ver)"
```
 
---
 
## Lancer le jeu
 
```bash
python main.py
```
 
Le meilleur score et les pièces sont enregistrés dans `save.json`, créé à la fin de la première partie. Pour repartir de zéro, il suffit de supprimer ce fichier.
 
---
 
## Lancer les tests
 
Les 97 tests (`pytest`) couvrent la logique du jeu (`capycalypse/logic/`) et une partie de l'interface (application, menu, intro, écran de fin, images) :
 
```bash
python -m pytest
```
 
---
 
## Architecture du projet
 
La logique métier (`capycalypse/logic/`) est strictement séparée de l'interface graphique (`capycalypse/ui/`) et n'importe jamais `pygame`, ce qui permet de tester les règles du jeu sans ouvrir de fenêtre :
 
```text
Capycalypse/
├── main.py                  # Point d'entrée du jeu
├── requirements.txt         # Dépendances (pygame, pytest)
├── pytest.ini               # Configuration pytest
├── assets/                  # Images, sons et musiques
├── docs/                    # Documentation du projet
├── capycalypse/
│   ├── config.py            # Constantes du jeu (écran, physique, vitesses, obstacles)
│   ├── logic/               # Logique pure (sans pygame)
│   │   ├── entity.py        # Classe de base : position, taille, collisions
│   │   ├── player.py        # Le capybara
│   │   ├── obstacles.py     # Les 6 obstacles
│   │   ├── coin.py          # Les pièces
│   │   ├── powerups.py      # Les objets à effet (bouclier)
│   │   ├── spawner.py       # Apparition au hasard et difficulté
│   │   ├── world.py         # L'état d'une partie
│   │   └── save.py          # Sauvegarde en JSON
│   └── ui/                  # Interface Pygame
│       ├── app.py           # Fenêtre et boucle principale
│       ├── assets.py        # Chargement des images
│       ├── background.py    # Décor défilant
│       ├── hud.py           # Score et pièces pendant la partie
│       └── scenes/          # Menu, intro, partie et écran de fin
└── tests/                   # Tests automatisés pytest
```
 
---
 
## Contribution & Équipe
 
- **Règles Git et Pull Requests** : voir [CONTRIBUTING.md](CONTRIBUTING.md).
- **Équipe** : Tavee (Scrum Master), Eyuel, Ruben, Arthur.
