# capycalypse/ui/scenes/play.py
import math
import random

import pygame

from capycalypse import config
from capycalypse.logic.coin import Coin
from capycalypse.logic.obstacles import AtomicBomb, Bird, Laser, LaserDrone, Meteor, Missile
from capycalypse.logic.player import Player
from capycalypse.logic.powerups import DoubleCoins, Magnet, PowerUp, Shield
from capycalypse.logic.world import MAGNET_RADIUS, World
from capycalypse.ui import assets, theme
from capycalypse.ui.background import EvolvingBackground, ScrollingBackground, make_placeholder_background
from capycalypse.ui.hud import Hud                                           # Affiche le score et les pièces pendant la partie (T25)
from capycalypse.ui.scenes.scene import Scene
from capycalypse.ui.skins import skin_frames                                 # Images du skin choisi dans la boutique (T44)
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
DEATH_FALL_MAX = 1.15                                                        # Durée max de la chute avant Game Over
DEATH_GROUND_WAIT = 0.35                                                     # Courte pause au sol avant Game Over


class PlayScene(Scene):
    """Scène de jeu : relie le monde (logique) au clavier, effets visuels, pause et chute au choc."""

    PAUSE_OPTIONS = ["Reprendre", "Recommencer", "Menu"]                     # Choix affichés dans le menu Pause

    def __init__(self, app):
        super().__init__(app)
        self.world = World()                                                 # Tout l'état de la partie (T13)
        self.background = EvolvingBackground()                               # Fond évolutif Terre → ciel → univers (T34)
        self.trail = RainbowTrail()                                          # Traînée arc-en-ciel (T35)
        self.hud = Hud()                                                     # Score, pièces, record et bonus (T25 / T32)
        self.player_frames = skin_frames(app.save.data["current_skin"])      # Skin choisi dans la boutique (T44)
        self.alert_font = pygame.font.Font(None, 36)
        self.popup_font = pygame.font.Font(None, 30)
        self.banner_font = pygame.font.Font(None, 42)
        self._entity_slots = {}                                              # id(entity) -> index séquentiel
        self._type_counters = {}                                             # type(entity) -> compteur

        # Record précédent pour afficher "NOUVEAU RECORD !" en direct pendant la partie
        self._previous_best = app.save.data.get("best_score", 0)
        self._record_announced = False
        self._record_banner_timer = 0.0

        # Effets visuels en jeu : textes flottants (+1, +2, bonus...), flash et tremblement d'écran
        self._popups = []
        self._shake_timer = 0.0
        self._shake_strength = 0.0
        self._flash_timer = 0.0
        self._flash_color = (255, 60, 60)
        self._prev_effects = set()

        # Animation de chute du capybara quand il est touché (avant d'afficher Game Over)
        self._dying = False
        self._death_timer = 0.0
        self._death_ground_timer = 0.0
        self._death_vy = 0.0
        self._death_angle = 0.0

        # État et ressources graphiques du menu Pause
        self.paused = False                                                  # True quand la partie est figée
        self.pause_selected = 0                                              # Option sélectionnée dans la pause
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

    def _set_music_paused(self, paused):
        """Met en pause ou reprend la musique pendant le menu Pause (si le son n'est pas muet)."""
        audio = getattr(self.app, "audio", None)
        if audio is None or not getattr(audio, "enabled", False) or getattr(audio, "muted", False):
            return
        if paused:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()

    def toggle_pause(self):
        """Met la partie en pause ou la reprend (bloqué pendant la chute de fin)."""
        if self._dying:
            return
        self.paused = not self.paused
        self._set_music_paused(self.paused)
        if self.paused:
            self.pause_selected = 0                                          # Revient sur "Reprendre" à chaque ouverture
            self.world.player.thrusting = False

    def _choose_pause_option(self):
        """Exécute l'option sélectionnée dans le menu Pause."""
        self._set_music_paused(False)
        if self.pause_selected == 0:                                         # "Reprendre"
            self.paused = False
        elif self.pause_selected == 1:                                       # "Recommencer"
            self.app.change_scene(PlayScene(self.app))
        elif self.pause_selected == 2:                                       # "Menu"
            from capycalypse.ui.scenes.menu import MenuScene
            self.app.change_scene(MenuScene(self.app))

    def _add_popup(self, text, x, y, color=theme.GOLD, duration=0.85):
        """Ajoute un petit texte flottant qui monte et s'efface au-dessus du joueur."""
        self._popups.append({
            "text": text,
            "x": x,
            "y": y,
            "color": color,
            "timer": duration,
            "duration": duration,
        })

    def _start_death_fall(self):
        """Déclenche la chute animée du capybara, le tremblement d'écran et le flash d'impact."""
        self._dying = True
        self._death_timer = 0.0
        self._death_ground_timer = 0.0
        self._death_vy = -260.0                                              # Petit sursaut arcade avant de tomber
        self._death_angle = 0.0
        self.world.player.thrusting = False
        self._shake_timer = 0.30
        self._shake_strength = 9.0
        self._flash_timer = 0.28
        self._flash_color = (255, 52, 52)

    def _update_death_fall(self, dt):
        """Fait tomber le capybara en tournoyant jusqu'au sol, puis ouvre l'écran Game Over."""
        self._death_timer += dt
        player = self.world.player
        ground_y = config.HEIGHT - config.GROUND_HEIGHT - player.height

        # Le décor ralentit doucement jusqu'à s'arrêter
        slow_factor = max(0.0, 1.0 - self._death_timer / 0.75)
        self.background.update(dt, self.world.speed * slow_factor, self.world.stage)

        # Chute soumise à la gravité + rotation jusqu'au sol
        if player.y < ground_y:
            self._death_vy += config.GRAVITY * dt
            player.y = min(ground_y, player.y + self._death_vy * dt)
            self._death_angle = (self._death_angle - 380 * dt) % 360
        else:
            player.y = ground_y
            self._death_ground_timer += dt

        self._update_visual_effects(dt)

        # Une fois posé au sol (ou durée max atteinte), on affiche Game Over
        if self._death_ground_timer >= DEATH_GROUND_WAIT or self._death_timer >= DEATH_FALL_MAX:
            from capycalypse.ui.scenes.game_over import GameOverScene
            self.app.change_scene(GameOverScene(self.app, self.world))

    def _update_visual_effects(self, dt):
        """Met à jour les popups flottants, le flash, le tremblement et le bandeau de record."""
        if self._shake_timer > 0:
            self._shake_timer = max(0.0, self._shake_timer - dt)
        if self._flash_timer > 0:
            self._flash_timer = max(0.0, self._flash_timer - dt)
        if self._record_banner_timer > 0:
            self._record_banner_timer = max(0.0, self._record_banner_timer - dt)

        alive = []
        for pop in self._popups:
            pop["y"] -= 55 * dt
            pop["timer"] -= dt
            if pop["timer"] > 0:
                alive.append(pop)
        self._popups = alive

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

        # Si le capybara a déjà été touché, on joue sa chute jusqu'au sol avant Game Over
        if self._dying:
            self._update_death_fall(dt)
            return

        # 1. Lire les touches : get_pressed() est vrai tant que la touche est enfoncée.
        keys = pygame.key.get_pressed()
        mouse_down = pygame.mouse.get_pressed()[0]                           # [0] = clic gauche
        self.world.player.thrusting = keys[pygame.K_SPACE] or mouse_down     # ESPACE ou clic = poussée

        # 2. Faire avancer toute la partie (joueur, obstacles, distance), le fond et la traînée.
        self.world.update(dt)
        self.background.update(dt, self.world.speed, self.world.stage)       # Le fond suit la vitesse et le monde actuel (T34)
        self.trail.update(dt, self.world.player, self.world.speed)           # La traînée suit le capybara (T35)

        # 3. Jouer un son et déclencher les retours visuels pour chaque message du monde (T36).
        player = self.world.player
        px = player.x + player.width / 2
        py = player.y - 8
        for event in self.world.events:
            self.app.audio.play(event)
            if event == "coin":
                gain = "+2" if "double" in self.world.effects else "+1"
                self._add_popup(gain, px + random.uniform(-12, 12), py, theme.GOLD, duration=0.65)
            elif event == "shield_break":
                # Flash cyan + petit tremblement quand le bouclier sauve le joueur
                self._shake_timer = 0.18
                self._shake_strength = 6.0
                self._flash_timer = 0.20
                self._flash_color = (92, 224, 255)
                self._add_popup("BOUCLIER BRISÉ !", px, py - 10, (92, 224, 255), duration=1.0)
        self.world.events.clear()

        # Détecte les nouveaux bonus activés pour afficher un popup clair
        current_effects = set(self.world.effects)
        effect_labels = {
            "shield": ("BOUCLIER !", (92, 224, 255)),
            "double": ("PIÈCES x2 !", theme.GOLD),
            "magnet": ("AIMANT !", (196, 130, 255)),
        }
        for eff in current_effects - self._prev_effects:
            if eff in effect_labels:
                txt, col = effect_labels[eff]
                self._add_popup(txt, px, py - 12, col, duration=1.0)
        self._prev_effects = current_effects

        # Annonce en direct dès qu'on dépasse son ancien record (si on avait déjà un record > 0)
        if not self._record_announced and self._previous_best > 0 and self.world.score > self._previous_best:
            self._record_announced = True
            self._record_banner_timer = 2.2

        self._update_visual_effects(dt)

        # 4. Collision mortelle : lancer la chute du capybara avant d'ouvrir Game Over
        if self.world.game_over:
            self._start_death_fall()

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
            variant = self.player_frames                                     # Le skin choisi remplace l'image de base (T44)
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

    def draw_entity(self, screen, entity, offset=(0, 0)):
        """Dessine le sprite animé correspondant à la classe de l'entité (aligné au pixel entier)."""
        name = self._sprite_name_for(entity)
        sprite = assets.image(name, (int(entity.width), int(entity.height)))
        screen.blit(sprite, (round(entity.x) + offset[0], round(entity.y) + offset[1]))

    def _draw_player(self, screen, offset=(0, 0)):
        """Dessine le capybara (avec rotation pendant la chute) + auras des power-ups actifs."""
        player = self.world.player
        name = self._sprite_name_for(player)
        sprite = assets.image(name, (int(player.width), int(player.height)))
        cx = round(player.x + player.width / 2) + offset[0]
        cy = round(player.y + player.height / 2) + offset[1]

        # 1. Effets visuels des bonus actifs autour du capybara
        if not self._dying:
            # Halo de l'aimant (montre la zone d'attraction autour du capybara)
            if "magnet" in self.world.effects:
                pulse = int(6 * math.sin(self.world.time * 8))
                ring_r = 56 + pulse
                ring = pygame.Surface((ring_r * 2 + 4, ring_r * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(ring, (196, 130, 255, 70), (ring_r + 2, ring_r + 2), ring_r, 3)
                screen.blit(ring, (cx - ring_r - 2, cy - ring_r - 2))

            # Étincelles dorées quand Pièces x2 est actif
            if "double" in self.world.effects:
                for i in range(4):
                    ang = self.world.time * 4.5 + i * (math.tau / 4)
                    sx = cx + round(math.cos(ang) * 46)
                    sy = cy + round(math.sin(ang) * 34)
                    pygame.draw.rect(screen, theme.GOLD, (sx - 2, sy - 2, 4, 4))

        # 2. Sprite du capybara (tournoyant s'il est en train de tomber)
        if self._dying:
            rotated = pygame.transform.rotate(sprite, self._death_angle)
            screen.blit(rotated, rotated.get_rect(center=(cx, cy)))
        else:
            screen.blit(sprite, (round(player.x) + offset[0], round(player.y) + offset[1]))

        # 3. Bulle lumineuse cyan par-dessus le capybara quand le bouclier est actif
        if not self._dying and "shield" in self.world.effects:
            r = 50 + int(3 * math.sin(self.world.time * 9))
            bubble = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(bubble, (92, 224, 255, 42), (r + 2, r + 2), r)
            pygame.draw.circle(bubble, (150, 244, 255, 190), (r + 2, r + 2), r, 3)
            screen.blit(bubble, (cx - r - 2, cy - r - 2))

    def _draw_rect_sprite(self, screen, name, rect, offset=(0, 0)):
        """Dessine un sprite redimensionné sur un rectangle (x, y, w, h) aligné au pixel entier."""
        x, y, w, h = rect
        iw, ih = int(w), int(h)
        if iw > 0 and ih > 0:
            sprite = assets.image(name, (iw, ih))
            screen.blit(sprite, (round(x) + offset[0], round(y) + offset[1]))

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

    def _draw_bomb_alert(self, screen, bomb, draw_lane=True, draw_badge=True):
        """Affiche une alerte très visible en haut + couloir de danger avant la chute d'une bombe atomique."""
        cx = int(bomb.x + bomb.width / 2)
        if cx < 0 or cx > config.WIDTH:
            return

        blink_on = int(self.world.time * 12) % 2 == 0
        bg_color = (220, 38, 38) if blink_on else (150, 24, 28)
        border_color = (255, 224, 71) if blink_on else (255, 122, 26)

        # 1. Couloir vertical translucide qui signale la zone de chute jusqu'au sol (derrière la bombe)
        if draw_lane:
            lane_w = int(bomb.width) + 12
            lane_h = config.HEIGHT - config.GROUND_HEIGHT
            lane = pygame.Surface((lane_w, lane_h), pygame.SRCALPHA)
            lane.fill((255, 68, 48, 52 if blink_on else 24))
            pygame.draw.line(lane, (255, 210, 63, 120 if blink_on else 55), (0, 0), (0, lane_h), 2)
            pygame.draw.line(lane, (255, 210, 63, 120 if blink_on else 55), (lane_w - 2, 0), (lane_w - 2, lane_h), 2)
            screen.blit(lane, (cx - lane_w // 2, 0))

        # 2. Panneau d'alerte carré arrondi clignotant en haut + "!" + flèche vers le bas (par-dessus)
        if draw_badge:
            box_size = 44
            box_x = max(12, min(config.WIDTH - box_size - 12, cx - box_size // 2))
            box_y = 12
            pygame.draw.rect(screen, (20, 10, 14), (box_x + 2, box_y + 3, box_size, box_size), border_radius=8)
            pygame.draw.rect(screen, bg_color, (box_x, box_y, box_size, box_size), border_radius=8)
            pygame.draw.rect(screen, border_color, (box_x, box_y, box_size, box_size), width=3, border_radius=8)

            excl = self.alert_font.render("!", True, (255, 245, 190))
            screen.blit(excl, excl.get_rect(center=(box_x + box_size // 2, box_y + box_size // 2)))

            arrow_y = box_y + box_size + 5
            pygame.draw.polygon(
                screen,
                border_color,
                [(cx - 10, arrow_y), (cx + 10, arrow_y), (cx, arrow_y + 11)],
            )

    def _draw_popups_and_banners(self, screen):
        """Dessine les popups flottants (+1, +2, bonus) et l'annonce en direct d'un nouveau record."""
        for pop in self._popups:
            ratio = max(0.0, pop["timer"] / pop["duration"])
            alpha = int(255 * min(1.0, ratio * 1.5))
            surf = self.popup_font.render(pop["text"], True, pop["color"])
            shadow = self.popup_font.render(pop["text"], True, theme.SHADOW)
            surf.set_alpha(alpha)
            shadow.set_alpha(alpha)
            rect = surf.get_rect(center=(round(pop["x"]), round(pop["y"])))
            screen.blit(shadow, (rect.x + 2, rect.y + 2))
            screen.blit(surf, rect)

        # Bandeau doré centré en haut quand on bat son record pendant la partie
        if self._record_banner_timer > 0:
            alpha = int(255 * min(1.0, self._record_banner_timer / 0.5))
            label = "NOUVEAU RECORD !"
            txt = self.banner_font.render(label, True, theme.GOLD)
            box_w = txt.get_width() + 44
            box_h = 46
            box = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
            pygame.draw.rect(box, (22, 14, 20, 210), (0, 0, box_w, box_h), border_radius=10)
            pygame.draw.rect(box, (*theme.GOLD, 240), (0, 0, box_w, box_h), width=2, border_radius=10)
            box.blit(txt, txt.get_rect(center=(box_w // 2, box_h // 2)))
            box.set_alpha(alpha)
            screen.blit(box, (config.WIDTH // 2 - box_w // 2, 76))

    def draw(self, screen):
        # Décalage du tremblement d'écran lors d'un choc (0 en temps normal)
        if self._shake_timer > 0:
            amp = int(self._shake_strength * (self._shake_timer / 0.30))
            offset = (random.randint(-amp, amp), random.randint(-amp, amp)) if amp > 0 else (0, 0)
        else:
            offset = (0, 0)

        self.background.draw(screen)                                         # D'abord le fond (derrière)

        for coin in self.world.coins:
            self.draw_entity(screen, coin, offset)

        for powerup in self.world.powerups:                                  # Les bonus (T32)
            self.draw_entity(screen, powerup, offset)

        if not self._dying:
            self.trail.draw(screen)                                          # Traînée dessinée AVANT le capybara (T35)
        self._draw_player(screen, offset)                                    # Le capybara (+ auras bonus / chute)

        pulse_frame = int(self.world.time * 10) % 2
        for obstacle in self.world.obstacles:
            if isinstance(obstacle, Laser):
                if obstacle.is_warning():
                    sprite_name = f"laser_warning_{pulse_frame}.png"
                else:
                    sprite_name = f"laser_beam_{pulse_frame}.png"
                self._draw_rect_sprite(screen, sprite_name, (obstacle.x, obstacle.y, obstacle.width, obstacle.height), offset)
            elif isinstance(obstacle, LaserDrone):
                if obstacle.is_aiming():
                    for beam in obstacle.beam_rects():
                        self._draw_rect_sprite(screen, f"laser_warning_vertical_{pulse_frame}.png", beam, offset)
                elif obstacle.is_firing():
                    for beam in obstacle.beam_rects():
                        self._draw_rect_sprite(screen, f"laser_beam_vertical_{pulse_frame}.png", beam, offset)
                self.draw_entity(screen, obstacle, offset)
                self._draw_rect_sprite(screen, f"laser_drone_base_{pulse_frame}.png", obstacle.base_rect(), offset)
            elif isinstance(obstacle, Missile) and obstacle.x > config.WIDTH:
                self._draw_missile_alert(screen, obstacle)
            else:
                if isinstance(obstacle, AtomicBomb) and obstacle.y < 140:
                    self._draw_bomb_alert(screen, obstacle, draw_badge=False)
                self.draw_entity(screen, obstacle, offset)
                if isinstance(obstacle, AtomicBomb) and obstacle.y < 140:
                    self._draw_bomb_alert(screen, obstacle, draw_lane=False)

        # Flash d'impact (rouge au choc, cyan quand le bouclier casse)
        if self._flash_timer > 0:
            flash = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
            alpha = int(115 * (self._flash_timer / 0.28))
            flash.fill((*self._flash_color, max(0, min(140, alpha))))
            screen.blit(flash, (0, 0))

        self._draw_popups_and_banners(screen)

        muted = bool(getattr(getattr(self.app, "audio", None), "muted", False))
        self.hud.draw(screen, self.world, best_score=self._previous_best, muted=muted)

        if self.paused:
            self._draw_pause_overlay(screen)                                 # Voile et panneau Pause par-dessus la partie figée
        elif not self._dying:
            # Rappel discret des raccourcis Pause, Plein écran et Son en bas à droite
            hint = self.pause_hint_font.render("P / ÉCHAP : Pause   ·   F11 : Plein écran   ·   M : Son", True, (220, 212, 216))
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
