import pygame

from capycalypse import config
from capycalypse.logic.coin import Coin
from capycalypse.logic.obstacles import AtomicBomb, Bird, Laser, LaserDrone, Meteor, Missile
from capycalypse.logic.player import Player
from capycalypse.logic.powerups import DoubleCoins, Magnet, PowerUp, Shield
from capycalypse.logic.world import World
from capycalypse.ui import assets, theme
from capycalypse.ui.background import EvolvingBackground, ScrollingBackground, make_placeholder_background
from capycalypse.ui.hud import Hud                                           # Affiche le score et les pièces pendant la partie (T25)
from capycalypse.ui.scenes.scene import Scene
from capycalypse.ui.trail import RainbowTrail                                # Traînée arc-en-ciel derrière le capybara (T35)

# Sprite par défaut de chaque entité (association classe -> fichier PNG)
SPRITES = {
    Player: "capybara_0.png",
    Coin: "coin_0.png",
    Bird: "bird_blue_0.png",
    Missile: "missile_red_0.png",
    Meteor: "meteor_fire_0.png",
    AtomicBomb: "atomic_bomb_green_0.png",
    LaserDrone: "laser_drone_0.png",
    Shield: "shield_0.png",
    DoubleCoins: "double_coins_0.png",
    Magnet: "magnet_0.png",
}

# Variantes visuelles et frames d'animation par classe d'entité
SPRITE_VARIANTS = {
    Player: [
        ["capybara_0.png", "capybara_1.png"],
    ],
    Coin: [
        ["coin_0.png", "coin_1.png", "coin_2.png", "coin_3.png"],
    ],
    Bird: [
        ["bird_blue_0.png", "bird_blue_1.png"],
        ["bird_red_0.png", "bird_red_1.png"],
        ["bird_green_0.png", "bird_green_1.png"],
    ],
    Missile: [
        ["missile_red_0.png", "missile_red_1.png"],
        ["missile_dark_0.png", "missile_dark_1.png"],
    ],
    Meteor: [
        ["meteor_fire_0.png", "meteor_fire_1.png"],
        ["meteor_plasma_0.png", "meteor_plasma_1.png"],
    ],
    AtomicBomb: [
        ["atomic_bomb_green_0.png", "atomic_bomb_green_1.png"],
        ["atomic_bomb_red_0.png", "atomic_bomb_red_1.png"],
    ],
    LaserDrone: [
        ["laser_drone_0.png", "laser_drone_1.png"],
    ],
    Shield: [
        ["shield_0.png", "shield_1.png"],
    ],
    DoubleCoins: [
        ["double_coins_0.png", "double_coins_1.png"],
    ],
    Magnet: [
        ["magnet_0.png", "magnet_1.png"],
    ],
}

ANIM_FPS = 8


class PlayScene(Scene):
    """Scène de jeu : relie le monde (logique) au clavier et à l'écran (avec menu Pause)."""

    PAUSE_OPTIONS = ["Reprendre", "Recommencer", "Menu"]                         # Choix affichés dans le menu Pause

    def __init__(self, app):
        super().__init__(app)
        self.world = World()                                                     # Tout l'état de la partie (T13)
        self.background = EvolvingBackground()                                   # Fond évolutif Terre → ciel → univers (T34)
        self.trail = RainbowTrail()                                              # Traînée arc-en-ciel (T35)
        self.hud = Hud()                                                         # Score et nombre de pièces en haut de l'écran (T25)
        self.alert_font = pygame.font.Font(None, 36)
        self._entity_slots = {}                                                  # id(entity) -> index séquentiel
        self._type_counters = {}                                                 # type(entity) -> compteur

        # État et ressources graphiques du menu Pause
        self.paused = False                                                      # True quand la partie est figée
        self.pause_selected = 0                                                  # Option sélectionnée dans la pause
        self.pause_title_font = pygame.font.Font(None, 76)
        self.pause_font = pygame.font.Font(None, 42)
        self.pause_hint_font = pygame.font.Font(None, 24)
        self._pause_veil = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        self._pause_veil.fill((12, 8, 16, 165))
        self._pause_button_rects = self._build_pause_button_rects()

    def _build_pause_button_rects(self):
        """Calcule les rectangles centrés des 3 boutons du menu Pause."""
        btn_w, btn_h = 320, 54
        start_y = 312
        gap = 68
        x = (config.WIDTH - btn_w) // 2
        return [pygame.Rect(x, start_y + i * gap, btn_w, btn_h) for i in range(len(self.PAUSE_OPTIONS))]

    def toggle_pause(self):
        """Met la partie en pause ou la reprend."""
        self.paused = not self.paused
        if self.paused:
            self.pause_selected = 0                                              # Revient sur "Reprendre" à chaque ouverture
            self.world.player.thrusting = False

    def _choose_pause_option(self):
        """Exécute l'option sélectionnée dans le menu Pause."""
        if self.pause_selected == 0:                                             # "Reprendre"
            self.paused = False
        elif self.pause_selected == 1:                                           # "Recommencer"
            self.app.change_scene(PlayScene(self.app))
        elif self.pause_selected == 2:                                           # "Menu"
            from capycalypse.ui.scenes.menu import MenuScene
            self.app.change_scene(MenuScene(self.app))

    def handle_event(self, event):
        """Gère l'ouverture/fermeture de la pause (P ou ÉCHAP) et sa navigation."""
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
            self.toggle_pause()
            return

        if not self.paused:
            return

        # Navigation souris dans le menu Pause
        if event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self._pause_button_rects):
                if rect.collidepoint(event.pos):
                    self.pause_selected = i
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self._pause_button_rects):
                if rect.collidepoint(event.pos):
                    self.pause_selected = i
                    self._choose_pause_option()
                    return

        # Navigation clavier dans le menu Pause
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DOWN:
                self.pause_selected = (self.pause_selected + 1) % len(self.PAUSE_OPTIONS)
            elif event.key == pygame.K_UP:
                self.pause_selected = (self.pause_selected - 1) % len(self.PAUSE_OPTIONS)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._choose_pause_option()

    def update(self, dt):
        # En pause : on fige complètement le jeu (physique, décor, traînée et temps)
        if self.paused:
            return

        # 1. Lire les touches : get_pressed() est vrai tant que la touche est enfoncée.
        keys = pygame.key.get_pressed()
        mouse_down = pygame.mouse.get_pressed()[0]                         # [0] = clic gauche
        self.world.player.thrusting = keys[pygame.K_SPACE] or mouse_down   # ESPACE ou clic = poussée

        # 2. Faire avancer toute la partie (joueur, obstacles, distance), le fond et la traînée.
        self.world.update(dt)
        self.background.update(dt, self.world.speed, self.world.stage)     # Le fond suit la vitesse et le monde actuel (T34)
        self.trail.update(dt, self.world.player, self.world.speed)         # La traînée suit le capybara (T35)

        # 3. Jouer un son pour chaque message du monde, puis vider la liste (T36).
        #    À faire avant le game over, sinon on n'entendrait pas le choc.
        for event in self.world.events:
            self.app.audio.play(event)
        self.world.events.clear()

        # Vérifier si game over
        if self.world.game_over:
            from capycalypse.ui.scenes.game_over import GameOverScene
            self.app.change_scene(GameOverScene(self.app, self.world))

    def _slot_for(self, entity):
        """Attribue un numéro séquentiel stable à chaque entité (évite id() % 2 == 0 en Python 64-bit)."""
        key = id(entity)
        if key not in self._entity_slots:
            if len(self._entity_slots) > 400:
                live_ids = {id(self.world.player)}
                live_ids.update(id(c) for c in self.world.coins)
                live_ids.update(id(o) for o in self.world.obstacles)
                live_ids.update(id(p) for p in self.world.powerups)
                self._entity_slots = {k: v for k, v in self._entity_slots.items() if k in live_ids}
            cls = type(entity)
            idx = self._type_counters.get(cls, 0)
            self._type_counters[cls] = idx + 1
            self._entity_slots[key] = idx
        return self._entity_slots[key]

    def _sprite_name_for(self, entity):
        """Choisit la variante et la frame d'animation courante pour une entité."""
        variants = SPRITE_VARIANTS.get(type(entity))
        if not variants:
            return SPRITES[type(entity)]

        slot = self._slot_for(entity)
        variant = variants[slot % len(variants)]

        # Vitesse et décalage d'animation selon le type d'entité
        fps = ANIM_FPS
        phase = 0
        if isinstance(entity, Player):
            fps = 12 if entity.thrusting else 6
        elif isinstance(entity, Coin):
            fps = 7
            phase = slot % len(variant)
        elif isinstance(entity, Bird):
            fps = 7
            phase = slot % 2
        elif isinstance(entity, (Missile, Meteor)):
            fps = 12
        elif isinstance(entity, PowerUp):
            fps = 4

        frame_index = (int(self.world.time * fps) + phase) % len(variant)
        return variant[frame_index]

    def draw_entity(self, screen, entity):
        """Dessine le sprite animé correspondant à la classe de l'entité (aligné au pixel entier)."""
        name = self._sprite_name_for(entity)
        sprite = assets.image(name, (int(entity.width), int(entity.height)))
        screen.blit(sprite, (round(entity.x), round(entity.y)))

    def _draw_rect_sprite(self, screen, name, rect):
        """Dessine un sprite redimensionné sur un rectangle (x, y, w, h) aligné au pixel entier."""
        x, y, w, h = rect
        iw, ih = int(w), int(h)
        if iw > 0 and ih > 0:
            sprite = assets.image(name, (iw, ih))
            screen.blit(sprite, (round(x), round(y)))

    def _draw_missile_alert(self, screen, missile):
        """Affiche une alerte clignotante sur le bord droit façon Jetpack Joyride avant l'arrivée du missile."""
        cy = int(missile.y + missile.height / 2)
        dist = missile.x - config.WIDTH
        # Clignote plus vite à mesure que le missile approche du bord droit
        urgent = dist < config.MISSILE_WARNING_OFFSET * 0.4
        blink_fps = 14 if urgent else 7
        blink_on = int(self.world.time * blink_fps) % 2 == 0

        # Fine ligne de visée translucide quand le missile est imminent
        if urgent:
            line_surf = pygame.Surface((config.WIDTH, 4), pygame.SRCALPHA)
            line_surf.fill((255, 50, 50, 110 if blink_on else 45))
            screen.blit(line_surf, (0, cy - 2))

        # Panneau d'alerte carré arrondi + point d'exclamation + flèche vers la gauche
        box_size = 42
        box_x = config.WIDTH - box_size - 16
        box_y = cy - box_size // 2

        bg_color = (220, 38, 38) if blink_on else (140, 20, 28)
        border_color = (255, 224, 71) if blink_on else (255, 122, 26)

        pygame.draw.rect(screen, (20, 10, 14), (box_x + 2, box_y + 3, box_size, box_size), border_radius=8)
        pygame.draw.rect(screen, bg_color, (box_x, box_y, box_size, box_size), border_radius=8)
        pygame.draw.rect(screen, border_color, (box_x, box_y, box_size, box_size), width=3, border_radius=8)

        # Symbole "!" au centre
        excl = self.alert_font.render("!", True, (255, 245, 190))
        screen.blit(excl, excl.get_rect(center=(box_x + box_size // 2, box_y + box_size // 2)))

        # Petite flèche pointant vers la gauche devant le panneau
        arrow_x = box_x - 6
        pygame.draw.polygon(
            screen,
            border_color,
            [(arrow_x - 10, cy), (arrow_x, cy - 8), (arrow_x, cy + 8)],
        )

    def draw(self, screen):
        self.background.draw(screen)                                       # D'abord le fond (derrière)

        for coin in self.world.coins:
            self.draw_entity(screen, coin)

        for powerup in self.world.powerups:                                # Les bonus (T32)
            self.draw_entity(screen, powerup)

        self.trail.draw(screen)                                            # Traînée dessinée AVANT le capybara (derrière lui) (T35)
        self.draw_entity(screen, self.world.player)                        # Le capybara

        pulse_frame = int(self.world.time * 10) % 2
        for obstacle in self.world.obstacles:
            if isinstance(obstacle, Laser):
                if obstacle.is_warning():
                    sprite_name = f"laser_warning_{pulse_frame}.png"
                else:
                    sprite_name = f"laser_beam_{pulse_frame}.png"
                self._draw_rect_sprite(screen, sprite_name, (obstacle.x, obstacle.y, obstacle.width, obstacle.height))
            elif isinstance(obstacle, LaserDrone):
                if obstacle.is_aiming():
                    for beam in obstacle.beam_rects():
                        self._draw_rect_sprite(screen, f"laser_warning_vertical_{pulse_frame}.png", beam)
                elif obstacle.is_firing():
                    for beam in obstacle.beam_rects():
                        self._draw_rect_sprite(screen, f"laser_beam_vertical_{pulse_frame}.png", beam)
                self.draw_entity(screen, obstacle)
                self._draw_rect_sprite(screen, f"laser_drone_base_{pulse_frame}.png", obstacle.base_rect())
            elif isinstance(obstacle, Missile) and obstacle.x > config.WIDTH:
                self._draw_missile_alert(screen, obstacle)
            else:
                self.draw_entity(screen, obstacle)
                # Indicateur d'alerte clignotant en haut tant qu'une bombe entre par le haut
                if isinstance(obstacle, AtomicBomb) and obstacle.y < 60:
                    cx = int(obstacle.x + obstacle.width / 2)
                    blink = int(self.world.time * 12) % 2 == 0
                    fill_col = (255, 220, 60) if blink else (239, 68, 68)
                    pygame.draw.polygon(screen, fill_col, [(cx - 12, 6), (cx + 12, 6), (cx, 24)])
                    pygame.draw.polygon(screen, (220, 38, 38), [(cx - 12, 6), (cx + 12, 6), (cx, 24)], 2)

        self.hud.draw(screen, self.world)                                  # En dernier, par-dessus tout (T25)

        if self.app.debug:                                                 # Mode debug (touche F3)
            self._draw_hitboxes(screen)

    def _draw_hitboxes(self, screen):
        """Mode debug : contour exact des rectangles utilisés pour les collisions."""
        def outline(entity, color):
            for rect in entity.hitboxes():
                pygame.draw.rect(screen, color, pygame.Rect(rect), 2)

        for item in self.world.coins + self.world.powerups:
            outline(item, (0, 255, 255))                                   # Cyan : à ramasser
        for obstacle in self.world.obstacles:
            # Rouge : touche = perdu. Jaune : pas encore dangereux (avertissement du laser)
            outline(obstacle, (255, 0, 0) if obstacle.is_dangerous() else (255, 255, 0))
        outline(self.world.player, (0, 255, 0))                            # Vert : le capybara
        if self.paused:
            self._draw_pause_overlay(screen)                               # Voile et panneau Pause par-dessus la partie figée
        else:
            # Rappel discret des raccourcis Pause et Son en bas à droite
            hint = self.pause_hint_font.render("P / ÉCHAP : Pause   ·   M : Son", True, (220, 212, 216))
            screen.blit(hint, (config.WIDTH - hint.get_width() - 18, config.HEIGHT - 28))

    def _draw_pause_overlay(self, screen):
        """Dessine l'écran de pause par-dessus la partie figée dans le thème du jeu."""
        screen.blit(self._pause_veil, (0, 0))
        cx = config.WIDTH // 2

        panel_rect = (cx - 210, 178, 420, 355)
        theme.draw_panel(screen, panel_rect, border_color=theme.ORANGE)

        theme.draw_text_shadow(screen, self.pause_title_font, "PAUSE", theme.ORANGE, (cx, 238), offset=(3, 4))
        pygame.draw.line(screen, theme.ORANGE, (cx - 120, 276), (cx + 120, 276), 2)

        for i, (label, rect) in enumerate(zip(self.PAUSE_OPTIONS, self._pause_button_rects)):
            theme.draw_button(screen, self.pause_font, label, rect, selected=(i == self.pause_selected))

        theme.draw_hints_bar(screen, self.pause_hint_font, [
            ("P / ÉCHAP", "Reprendre"),
            ("FLÈCHES", "Choisir"),
            ("ENTRÉE", "Valider"),
            ("M", "Son"),
        ])

    def stop(self):
        # TODO : A revoir car pas arret sur image mais création du début de la scène de test
        self.background = ScrollingBackground(make_placeholder_background(), speed_factor=0)
