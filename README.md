<div align="center">

<img src="docs/media/banner.png" alt="Capycalypse — L'Apocalypse du Capybara" width="100%" />

# 🦫 CAPYCALYPSE

**Jeu d'arcade endless runner en pixel art développé en Python & Pygame**  
*Fuis l'apocalypse, esquive les missiles et traverse trois mondes propulsé par un arc-en-ciel.*

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Pygame-2.6-2EA44F?style=for-the-badge&logo=python&logoColor=white)](https://www.pygame.org/)
[![Tests](https://img.shields.io/badge/Pytest-114%20tests%20verts-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](#tests-automatisés)
[![Sprint](https://img.shields.io/badge/Version-Sprint%203-FF7A1A?style=for-the-badge)](https://github.com/Joetyson1403/Capycalypse/releases)

<br />

<img src="docs/media/trailer.gif" alt="Bande-annonce Capycalypse" width="720" />

<br />

[Présentation](#-lhistoire) •
[Aperçu en jeu](#-aperçu-des-3-mondes) •
[Fonctionnalités](#-fonctionnalités) •
[Contrôles](#-contrôles) •
[Installation](#-installation--lancement) •
[Architecture](#-architecture) •
[Tests](#-tests-automatisés) •
[Équipe](#-contribution--équipe)

</div>

---

## 🔥 L'histoire

> **An 2147.** L'apocalypse frappe la Terre : les missiles pleuvent et une bombe atomique explose près du Pérou.  
> Chassé par les radiations, un seul être garde son calme légendaire : **le capybara**.  
> Propulsé par un arc-en-ciel, il s'élance vers le ciel puis vers l'espace pour survivre…

---

## 🌍 Aperçu des 3 mondes

Au fil de la distance parcourue, le décor évolue en **parallaxe 3 couches** (façon *Jetpack Joyride*) avec un **fondu fluide d'une seconde** et des particules d'ambiance propres à chaque zone :

| Zone 1 · Terre en ruines (`0 m`) | Zone 2 · Haute atmosphère (`1000 m`) | Zone 3 · Univers (`2500 m`) |
| :---: | :---: | :---: |
| ![Terre en ruines](docs/media/screen_earth.png) | ![Haute atmosphère](docs/media/screen_sky.png) | ![Univers](docs/media/screen_space.png) |
| Ciel crépusculaire, cité en ruines, piste danger & braises | Stratosphère, nuages en couches, stations météo & vent | Nébuleuses, planètes à anneaux, satellites & étoiles |

---

## ✨ Fonctionnalités

- **Physique arcade fluide** : gravité continue, poussée réactive au clavier ou à la souris, maintien dans les limites de l'écran et affichage net (VSync + prise en charge DPI Windows).
- **Traînée arc-en-ciel dynamique** : 6 bandes colorées qui suivent en douceur la trajectoire du capybara.
- **Décors évolutifs en parallaxe** : 3 mondes (`earth` → `sky` → `space`) composés chacun de 3 calques défilant à des vitesses différentes, avec transition en fondu.
- **6 obstacles progressifs** : chaque danger se débloque à un palier précis, avec des alertes visuelles avant l'arrivée des missiles, lasers et bombes :

| Palier | Obstacle | Comportement |
| :---: | :--- | :--- |
| **0 m** | 🐦 **Oiseau** | Oscille verticalement en sinusoïde (3 variantes de couleur) |
| **100 m** | 🚀 **Missile** | Alerte clignotante sur le bord droit puis traverse l'écran à grande vitesse |
| **200 m** | ☄️ **Météorite** | Plonge en diagonale vers la trajectoire du joueur |
| **350 m** | ☢️ **Bombe atomique** | Alerte en haut de l'écran puis chute libre accélérée |
| **500 m** | ⚡ **Laser horizontal** | Phase d'avertissement clignotante puis rayon mortel sur toute la largeur |
| **1000 m** | 🤖 **Drone laser** | Double rayon vertical avec un passage à viser au bon moment |

- **Pièces & Score** : groupes de pièces en ligne ou en vague, compteur de mètres en direct (HUD) et sauvegarde automatique du meilleur score et du total de pièces dans `save.json`.
- **Audio complet** : musique en boucle, effets sonores dédiés (pièce, choc, objet) et coupure instantanée avec la touche `M`.
- **Scène d'introduction & Menus** : intro scénarisée au premier lancement, menu principal avec consultation du record et écran de fin de partie.
- **Sprites pixel art animés** : toutes les entités disposent d'animations et de variantes visuelles avec hitboxes ajustées.

---

## 🎮 Contrôles

| Écran | Touche / Action | Effet |
| :--- | :--- | :--- |
| **Menu & Fin de partie** | `↑` / `↓` | Naviguer entre les options |
| **Menu & Fin de partie** | `ENTRÉE` ou `ESPACE` | Valider le choix |
| **Meilleur score** | `ENTRÉE`, `ESPACE` ou `ÉCHAP` | Revenir au menu |
| **Introduction** | `ESPACE` | Passer l'histoire et lancer la partie |
| **En jeu** | `ESPACE` ou `Clic gauche` *(maintenir)* | Activer la poussée (monter) |
| **En jeu** | *Relâcher* | Laisser le capybara redescendre |
| **Partout** | `M` | Couper / remettre la musique et les sons |
| **Fin de partie** | `R` / `ÉCHAP` | Rejouer rapidement / Retourner au menu |
| **Fenêtre** | Croix (`×`) ou *Quitter* | Fermer le jeu proprement |

---

## 🚀 Installation & Lancement

### Prérequis
- **Python 3.13** ([python.org](https://www.python.org/) — penser à cocher *« Add python.exe to PATH »* sous Windows)
- **Git**

### Mise en place

```bash
# 1. Cloner le dépôt
git clone https://github.com/Joetyson1403/Capycalypse.git
cd Capycalypse

# 2. Créer et activer l'environnement virtuel
python -m venv .venv

# Windows (PowerShell) :
.venv\Scripts\activate
# macOS / Linux :
# source .venv/bin/activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer le jeu
python main.py
```

> 💡 **Astuce PowerShell** : si l'activation de `.venv` est bloquée, exécuter une seule fois :  
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

Le meilleur score et les pièces cumulées sont enregistrés dans `save.json` à la racine du projet (il suffit de le supprimer pour réinitialiser la sauvegarde).

---

## 🧪 Tests automatisés

Toute la logique métier et les principaux écrans sont couverts par **114 tests `pytest`** exécutables sans ouvrir de fenêtre :

```bash
python -m pytest
```

---

## 🏗️ Architecture

Le projet applique une **séparation stricte entre logique et affichage** : aucun fichier de `capycalypse/logic/` n'importe `pygame`, ce qui garantit un code modulaire et testable sans écran.

```mermaid
flowchart LR
    Input["Clavier / Souris"] --> App["App (Boucle VSync)"]
    App --> Scene["Scene (Menu / Intro / Play / GameOver)"]
    Scene -->|"update(dt)"| World["World (Logique pure, sans pygame)"]
    World -->|"world.events"| Audio["Audio (Musique & SFX)"]
    World -->|"player, obstacles, coins, stage"| Scene
    Scene -->|"draw(screen)"| Screen["Écran 1280×720"]
```

<details>
<summary><strong>📂 Arborescence complète du projet</strong></summary>

```text
Capycalypse/
├── main.py                      # Point d'entrée de l'application
├── requirements.txt             # Dépendances (pygame, pytest)
├── pytest.ini                   # Configuration pytest
├── CONTRIBUTING.md              # Règles Git et workflow d'équipe
├── assets/
│   ├── images/                  # Sprites pixel art animés et calques parallaxe
│   ├── music/                   # Musique de fond (.ogg)
│   └── sounds/                  # Effets sonores (.wav)
├── docs/
│   ├── graphs/                  # Graphiques de suivi de sprints
│   └── media/                   # Bannière, GIF trailer et captures d'écran
├── capycalypse/
│   ├── config.py                # Constantes (écran, physique, vitesses, obstacles)
│   ├── logic/                   # Logique pure (0 import pygame)
│   │   ├── entity.py            # Classe mère : position, taille, collisions AABB
│   │   ├── player.py            # Physique du capybara (gravité, poussée, limites)
│   │   ├── obstacles.py         # Les 6 types d'obstacles (héritage + polymorphisme)
│   │   ├── coin.py              # Pièces collectables
│   │   ├── powerups.py          # Objets à effet temporaire (bouclier…)
│   │   ├── spawner.py           # Génération procédurale et difficulté progressive
│   │   ├── world.py             # État complet d'une partie, score et paliers (stage)
│   │   └── save.py              # Lecture / écriture de la sauvegarde JSON
│   └── ui/                      # Interface Pygame
│       ├── app.py               # Fenêtre, DPI Windows, VSync et boucle principale
│       ├── assets.py            # Chargement et mise en cache des images
│       ├── audio.py             # Gestionnaire de musique et d'effets sonores
│       ├── background.py        # Décor parallaxe 3 couches et fondu entre mondes
│       ├── trail.py             # Traînée arc-en-ciel 6 couleurs
│       ├── hud.py               # Affichage du score et des pièces en jeu
│       └── scenes/              # MenuScene, IntroScene, PlayScene, GameOverScene
└── tests/                       # Suite de tests unitaires pytest
```

</details>

---

## 🤝 Contribution & Équipe

- **Workflow Git** : `develop` pour l'intégration continue du sprint, une branche dédiée par tâche (`feature/`, `fix/`, `test/`, `docs/`), Pull Request relue par un autre membre, puis fusion vers `main` en fin de sprint. Voir [CONTRIBUTING.md](CONTRIBUTING.md).

| Membre | Rôle |
| :--- | :--- |
| **Tavee** | Scrum Master & Développeur |
| **Ruben** | Développeur |
| **Eyuel** | Développeur |
| **Arthur** | Développeur |
