# Capycalypse

Jeu d'arcade endless runner en Python / Pygame où un capybara équipé d'un jetpack tente de survivre en volant à travers les obstacles.

> **Version actuelle : Release `sprint-1` — *Le capybara vole*** (MVP jouable)

---

## Fonctionnalités (Sprint 1)

- **Fenêtre & boucle de jeu** (`1280×720` à `60 FPS`) avec gestion de scènes (`MenuScene`, `PlayScene`).
- **Menu principal** : navigation au clavier (*Jouer*, *Quitter*).
- **Physique du capybara** : gravité continue, poussée fluide vers le haut et maintien dans les limites de l'écran.
- **Défilement infini** du décor en arrière-plan (`ScrollingBackground`) et suivi de la distance parcourue dans `World`.
- **Premiers obstacles & collisions** : apparition aléatoire d'oiseaux et de missiles avec écart garanti, détection de collision AABB et arrêt de la partie en cas d'impact.

---

## Contrôles

| Écran | Touche / Action | Effet |
| :--- | :--- | :--- |
| **Menu** | `↑` / `↓` | Naviguer entre les options |
| **Menu** | `ENTRÉE` | Valider l'option sélectionnée |
| **En jeu** | `ESPACE` ou `Clic gauche` (maintenir) | Activer le jetpack (monter) |
| **En jeu** | Relâcher | Laisser le capybara descendre |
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

---

## Lancer les tests

Les tests unitaires (`pytest`) couvrent la logique du jeu (`capycalypse/logic/`), l'application et le menu :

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
├── capycalypse/
│   ├── config.py            # Constantes du jeu (écran, physique, vitesses, obstacles)
│   ├── logic/               # Logique pure (sans pygame) : Player, Entity, World, Spawner, Obstacles
│   └── ui/                  # Interface Pygame : App, Background, Scenes (Menu, Play...)
└── tests/                   # Tests automatisés pytest
```

---

## Contribution & Équipe

- **Règles Git et Pull Requests** : voir [CONTRIBUTING.md](CONTRIBUTING.md).
- **Équipe** : Tavee (Scrum Master), Eyuel, Ruben, Arthur.
