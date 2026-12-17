# Architecture de Capycalypse

Ce document explique **comment le jeu est construit**, quelles sont les classes principales et comment elles discutent entre elles.
Si tu découvres le projet pour la première fois, retiens une seule règle d'or : **le cerveau du jeu (`logic/`) ne s'occupe jamais de l'écran (`ui/`)**.

---

## L'idée générale en 30 secondes

Le projet est séparé en deux dossiers qui ont chacun un rôle précis :

1. **`capycalypse/logic/` — Les règles du jeu (sans Pygame)**
   - Contient la physique du capybara, le calcul du score, les collisions, la génération aléatoire et la sauvegarde.
   - **N'importe jamais `pygame`** : on peut ainsi exécuter tous les tests automatiques (`python -m pytest`) en moins de 2 secondes, sans ouvrir de fenêtre.
2. **`capycalypse/ui/` — L'affichage, les touches et le son (avec Pygame)**
   - Lit le clavier/souris, demande à `logic/` de faire avancer la partie, puis dessine les images (`assets/images/`), le décor et joue les sons (`assets/sounds/`, `assets/music/`).

---

## Comment lire le diagramme de classes ?

Avant de regarder le schéma ci-dessous, voici la signification des flèches :

| Symbole | Nom | Ce que ça veut dire en français | Exemple |
| :--- | :--- | :--- | :--- |
| `A <\|-- B` | **Héritage** | « `B` **est un** `A` » (`B` récupère le code de `A` et l'adapte) | `Bird` hérite d'`Obstacle` |
| `A *-- B` | **Composition** | « `A` **possède** `B` » (`B` n'existe que dans `A`) | `World` possède `Player` et `Spawner` |
| `A o-- B` | **Agrégation** | « `A` **contient une liste de** `B` » | `World` contient une liste d'`Obstacle` |
| `A --> B` | **Association** | « `A` **connaît / utilise** `B` » | `App` utilise la `Scene` active |
| `A ..> B` | **Dépendance** | « `A` **crée ou ouvre** `B` ponctuellement » | `Spawner` crée des `Coin` ; `MenuScene` ouvre `PlayScene` |

---

## 1. Diagramme de classes

```mermaid
classDiagram
    %% =========================================================
    %% PARTIE 1 : LOGIQUE PURE (capycalypse/logic/ - pas de pygame)
    %% =========================================================

    %% Classe parente de tout ce qui bouge et peut se toucher dans le jeu
    class Entity {
        +float x
        +float y
        +float width
        +float height
        +bool active
        +update(dt, scroll_speed)
        +hitbox()
        +hitboxes()
        +collides(other) bool
    }

    %% Le capybara contrôlé par le joueur
    class Player {
        +float vy
        +bool thrusting
        +hitbox()
        +update(dt, scroll_speed)
        +keep_on_screen()
    }

    %% Pièce à ramasser pour augmenter le compteur
    class Coin {
        +int value
        +update(dt, scroll_speed)
    }

    %% Classe parente de tous les dangers
    class Obstacle {
        +update(dt, scroll_speed)
        +is_dangerous() bool
    }

    class Bird {
        +float time
        +float base_y
        +hitbox()
        +update(dt, scroll_speed)
    }

    class Missile {
        +hitbox()
        +update(dt, scroll_speed)
    }

    class Meteor {
        +float angle
        +hitbox()
        +update(dt, scroll_speed)
    }

    class AtomicBomb {
        +float vy
        +hitbox()
        +update(dt, scroll_speed)
    }

    class Laser {
        +float timer
        +update(dt, scroll_speed)
        +is_warning() bool
        +is_dangerous() bool
    }

    class LaserDrone {
        +float timer
        +float gap_y
        +update(dt, scroll_speed)
        +is_firing() bool
        +is_aiming() bool
        +base_rect()
        +beam_rects()
        +hitboxes()
    }

    %% Classe parente des objets à effet temporaire
    class PowerUp {
        +float DURATION
        +update(dt, scroll_speed)
        +apply(world)
    }

    class Shield {
        +float DURATION
        +apply(world)
    }

    class DoubleCoins {
        +apply(world)
    }

    class Magnet {
        +apply(world)
    }

    %% Générateur aléatoire mais reproductible (grâce à random.Random)
    class Spawner {
        +Random rng
        +float distance_until_next
        +float distance_until_coins
        +float time_until_powerup
        +update(dt, world)
        +create_obstacle(score)
        +create_powerup()
        +create_coin_group()
    }

    %% Le cœur de la partie : contient tout l'état du jeu en cours
    class World {
        +Player player
        +Spawner spawner
        +list obstacles
        +list coins
        +int coins_collected
        +list powerups
        +dict effects
        +float speed
        +float distance_px
        +float time
        +bool game_over
        +list events
        +int score
        +str stage
        +update(dt)
    }

    %% Lit et écrit save.json pour garder record, pièces et skins entre deux lancements
    class SaveManager {
        +Path path
        +dict data
        +load() dict
        +save()
        +submit_score(score) bool
        +buy(skin, price) bool
        +select_skin(skin) bool
    }

    %% =========================================================
    %% PARTIE 2 : INTERFACE PYGAME (capycalypse/ui/)
    %% =========================================================

    %% Fenêtre principale et boucle de jeu (60+ FPS)
    class App {
        +Surface screen
        +Clock clock
        +bool running
        +Scene scene
        +bool intro_seen
        +SaveManager save
        +Audio audio
        +change_scene(scene)
        +handle_event(event)
        +run()
    }

    %% Gère la musique en boucle et les bruitages
    class Audio {
        +bool muted
        +bool enabled
        +dict sounds
        +play(name)
        +play_music()
        +toggle_mute()
    }

    %% Classe parente de tous les écrans du jeu (polymorphisme)
    class Scene {
        +App app
        +handle_event(event)
        +update(dt)
        +draw(screen)
    }

    class MenuScene {
        +int selected
        +bool showing_best_score
        +float time
        +handle_event(event)
        +update(dt)
        +choose()
        +draw(screen)
    }

    class IntroScene {
        +float y
        +float time
        +handle_event(event)
        +update(dt)
        +start_game()
        +draw(screen)
    }

    class PlayScene {
        +World world
        +EvolvingBackground background
        +RainbowTrail trail
        +Hud hud
        +list player_frames
        +bool paused
        +int pause_selected
        +toggle_pause()
        +handle_event(event)
        +update(dt)
        +draw_entity(screen, entity)
        +draw(screen)
    }

    %% Boutique de skins : acheter et équiper des apparences avec ses pièces (T44)
    class ShopScene {
        +list skins
        +int selected
        +str message
        +float time
        +handle_event(event)
        +update(dt)
        +select(index)
        +choose()
        +draw(screen)
    }

    class GameOverScene {
        +World world
        +int selected
        +bool new_record
        +float time
        +handle_event(event)
        +update(dt)
        +choose()
        +draw(screen)
    }

    %% Décors parallaxe Terre -> Ciel -> Univers avec fondu de 1 s
    class EvolvingBackground {
        +dict stages
        +str current_stage
        +str next_stage
        +float fade_timer
        +update(dt, scroll_speed, stage)
        +draw(screen)
    }

    class ParallaxStage {
        +list layers
        +update(dt, scroll_speed)
        +draw(screen)
    }

    class ScrollingBackground {
        +Surface image
        +float offset
        +float speed_factor
        +update(dt, scroll_speed)
        +draw(screen)
    }

    %% Traînée 6 couleurs derrière le capybara
    class RainbowTrail {
        +deque points
        +update(dt, player, scroll_speed)
        +draw(screen)
    }

    %% Affichage en haut de l'écran (score, pièces, bonus restants)
    class Hud {
        +Font font
        +text(screen, text, x, y, color)
        +draw(screen, world)
        +draw_effects(screen, effects)
    }

    %% ===== HÉRITAGE =====
    Entity <|-- Player
    Entity <|-- Coin
    Entity <|-- Obstacle
    Entity <|-- PowerUp

    Obstacle <|-- Bird
    Obstacle <|-- Missile
    Obstacle <|-- Meteor
    Obstacle <|-- AtomicBomb
    Obstacle <|-- Laser
    Obstacle <|-- LaserDrone

    PowerUp <|-- Shield
    PowerUp <|-- DoubleCoins
    PowerUp <|-- Magnet

    Scene <|-- MenuScene
    Scene <|-- IntroScene
    Scene <|-- PlayScene
    Scene <|-- ShopScene
    Scene <|-- GameOverScene

    %% ===== COMPOSITIONS & ASSOCIATIONS =====
    World *-- Player
    World *-- Spawner
    World o-- Obstacle
    World o-- Coin
    World o-- PowerUp

    Spawner ..> Obstacle : crée
    Spawner ..> Coin : crée
    Spawner ..> PowerUp : crée

    App *-- SaveManager
    App *-- Audio
    App --> Scene : scene active

    PlayScene *-- World
    PlayScene *-- EvolvingBackground
    PlayScene *-- RainbowTrail
    PlayScene *-- Hud
    PlayScene ..> Audio : joue les sons

    Hud ..> World : lit score/effets
    EvolvingBackground *-- ParallaxStage
    ParallaxStage *-- ScrollingBackground

    GameOverScene --> World : lit score/pièces
    GameOverScene ..> SaveManager : enregistre record
    MenuScene ..> SaveManager : lit record
    MenuScene ..> IntroScene : 1re partie
    MenuScene ..> PlayScene
    MenuScene ..> ShopScene : Boutique
    ShopScene ..> MenuScene : retour
    ShopScene ..> SaveManager : achète/équipe skin
    ShopScene ..> Audio : son powerup
    IntroScene ..> PlayScene
    PlayScene ..> GameOverScene : game_over
    PlayScene ..> SaveManager : lit current_skin
    GameOverScene ..> PlayScene
    GameOverScene ..> MenuScene
```

> **Note :** `config.py` (constantes), `paths.py` (chemins bundle/sauvegarde), `ui/assets.py` (cache d'images), `ui/theme.py` (style des boutons/panneaux) et `ui/skins.py` (catalogue des skins `SKINS` et `skin_frames()`) sont des modules de constantes/fonctions sans classe ; c'est pourquoi ils n'apparaissent pas comme des classes dans ce diagramme.

---

## 2. Comprendre chaque fichier en un coup d'œil

### Côté Logique (`capycalypse/logic/`)
- **`entity.py` (`Entity`)** : la brique de base. Tout ce qui apparaît en partie (joueur, pièce, obstacle, bonus) a une position `(x, y)`, une taille `(width, height)`, un booléen `active` et sait vérifier s'il touche un autre objet via `collides()` (algorithme **AABB** : chevauchement de deux rectangles).
- **`player.py` (`Player`)** : applique la gravité vers le bas, la poussée vers le haut quand `thrusting` est `True`, et bloque le capybara entre le plafond (`y = 0`) et le sol (`keep_on_screen()`).
- **`obstacles.py` (`Obstacle` et ses 6 enfants)** : chaque obstacle hérite d'`Obstacle` mais redéfinit `update()` à sa façon :
  - `Bird` ondule avec un sinus (`math.sin`).
  - `Missile` fonce plus vite que le décor (`+ 500 px/s`) et sa hitbox exclut la flamme arrière.
  - `Meteor` tombe en diagonale selon un angle.
  - `AtomicBomb` tombe du haut en accélérant.
  - `Laser` prévient 1 s sans tuer (`is_warning()`), puis devient mortel 1 s (`is_dangerous()`).
  - `LaserDrone` avance lentement avec une base au sol et tire deux rayons verticaux espacés d'un passage sûr (`gap_y`).
- **`coin.py` & `powerups.py` (`Coin`, `PowerUp`, `Shield`, `DoubleCoins`, `Magnet`)** : avancent avec le décor ; chaque bonus implémente `apply(world)` pour activer son effet dans `world.effects`.
- **`spawner.py` (`Spawner`)** : mesure la distance parcourue (et non le temps) pour faire apparaître les obstacles à un écart toujours franchissable, débloquer les obstacles difficiles selon les mètres (`UNLOCKS`), et placer pièces ou bonus au milieu des écarts.
- **`world.py` (`World`)** : l'état complet d'une partie. À chaque image, `World.update(dt)` fait avancer tout le monde, gère les effets actifs, détecte les collisions, remplit `events` (`"coin"`, `"powerup"`, `"hit"`) et calcule `world.score` (mètres) et `world.stage` (`"earth"`, `"sky"` ou `"space"`).
- **`save.py` (`SaveManager`)** : lit et écrit `save.json` en toute sécurité (record, pièces cumulées, liste des skins débloqués et skin porté via `buy()` / `select_skin()`, en repartant de zéro si le fichier est absent ou corrompu).

### Côté Interface (`capycalypse/ui/`)
- **`app.py` (`App`)** : ouvre la fenêtre `1280×720`, gère la musique (`Audio`), la sauvegarde (`SaveManager`), le calcul de `dt` (temps écoulé depuis l'image précédente) et appelle la `Scene` active à chaque tour de boucle.
- **`scenes/` (`Scene` et les 5 écrans)** : `App` ne sait jamais quel écran est affiché ; elle appelle toujours `handle_event()`, `update(dt)` et `draw(screen)` grâce au **polymorphisme** :
  1. `MenuScene` : choix *Jouer*, *Meilleur score*, *Boutique*, *Quitter*.
  2. `IntroScene` : texte défilant façon générique qui raconte l'histoire (jouée uniquement avant la première partie).
  3. `PlayScene` : relie le clavier à `World`, gère le menu Pause (`P` / `ÉCHAP`), dessine les sprites animés (avec le skin équipé via `ui/skins.py`) via `assets.image()` (cache mémoire) et les effets visuels.
  4. `ShopScene` : boutique de skins (`Classique`, `Doré`, `Astronaute`, `Robot`) permettant d'acheter avec les pièces sauvegardées (`SaveManager.buy()`) et d'équiper un skin (`SaveManager.select_skin()`).
  5. `GameOverScene` : enregistre le record via `app.save`, affiche *« Nouveau record ! »* si battu, et propose *Rejouer*, *Menu* ou *Quitter*.
- **`background.py` (`EvolvingBackground`, `ParallaxStage`, `ScrollingBackground`)** : fait défiler 3 couches de décor à des vitesses différentes (effet de profondeur) et réalise un fondu de 1 s quand `world.stage` change (*Terre → Ciel → Univers*).
- **`trail.py` (`RainbowTrail`)** & **`hud.py` (`Hud`)** : dessinent respectivement la traînée arc-en-ciel derrière le capybara et le score / pièces / minuteurs de bonus en haut de l'écran.

---

## 3. Flux d'une image (boucle à 60+ FPS)

À chaque image (environ toutes les `0,016 s`), le jeu répète toujours le même cycle :
**Clavier / Souris → `Scene` → `World` → `Scene` → Écran & Audio**.

```mermaid
flowchart LR
    Input["1. Clavier / Souris<br/>(ESPACE, clic gauche, M)"] --> App["2. App.run()<br/>calcule dt et lit les événements"]
    App --> SceneIn["3. PlayScene.update(dt)<br/>met à jour player.thrusting"]
    SceneIn --> World["4. World.update(dt)<br/>physique, spawner, collisions,<br/>score, stage, events"]
    World --> SceneOut["5. PlayScene.update(dt)<br/>met à jour décor & traînée,<br/>joue les sons de world.events"]
    SceneOut --> Draw["6. PlayScene.draw(screen)<br/>fond -> pièces -> bonus -> traînée<br/>-> capybara -> obstacles -> HUD"]
    Draw --> Screen["7. pygame.display.flip()<br/>affiche l'image à l'écran"]
    SceneOut --> Sound["Audio.play()<br/>joue coin / powerup / hit"]
```

### Séquence détaillée pendant une partie

Ce diagramme montre **dans quel ordre précis** les objets s'appellent pendant une seule image :

```mermaid
sequenceDiagram
    participant U as Joueur (Clavier/Souris)
    participant A as App
    participant P as PlayScene
    participant W as World
    participant AU as Audio
    participant S as Écran (Pygame)

    %% 1. Mesure du temps et lecture des touches
    A->>A: Calcule dt (temps depuis la dernière image)
    U->>A: Appui touche (ex. M, ESPACE, croix)
    A->>P: handle_event(event)

    %% 2. Mise à jour de la logique (cerveau du jeu)
    A->>P: update(dt)
    P->>W: player.thrusting = ESPACE ou clic gauche
    P->>W: world.update(dt)
    Note over W: Spawner + Player + Obstacles<br/>+ Coins + PowerUps + Collisions
    W-->>P: État à jour (score, stage, events, game_over)

    %% 3. Effets visuels et sons en réaction à World
    P->>P: background.update(dt, speed, stage)
    P->>P: trail.update(dt, player, speed)
    P->>AU: play(event) pour chaque message de world.events

    %% 4. Changement d'écran éventuel si collision mortelle
    alt world.game_over == True
        P->>A: change_scene(GameOverScene(app, world))
    end

    %% 5. Dessin final à l'écran
    A->>P: draw(screen)
    P->>S: Dessine fond, pièces, bonus, traînée, capybara, obstacles, HUD
    A->>S: pygame.display.flip() (affiche l'image complète)
```

---

## 4. Pourquoi cette architecture est bien pensée ? (Résumé pour la présentation)

| Concept | Où dans le code | Pourquoi c'est utile |
| :--- | :--- | :--- |
| **Héritage** | `Entity` → `Player`, `Coin`, `Obstacle`, `PowerUp` ; `Scene` → 5 écrans | Évite de copier-coller `x`, `y`, `width`, `height` et `collides()` dans 12 fichiers différents. |
| **Polymorphisme** | `update(dt, scroll_speed)` sur chaque entité ; `apply(world)` sur `PowerUp` ; `draw(screen)` sur `Scene` | `World` met à jour tous les obstacles sans faire de gros `if/elif` ; `App` pilote n'importe quel écran de la même façon. |
| **Multi-hitbox** | `Entity.hitboxes()` surchargée par `LaserDrone` | Permet à un obstacle simple d'avoir 1 hitbox, et au `LaserDrone` d'en avoir 2 (en visée) ou 4 (en tir : drone + base + 2 rayons). |
| **Découplage UI / Logique** | `World.events`, `World.stage`, dictionnaire `SPRITES` dans `play.py` | La logique ignore les images et les sons : on peut changer les graphismes ou tester la physique avec `pytest` sans toucher aux règles du jeu. |
