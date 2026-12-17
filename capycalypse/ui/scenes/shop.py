# capycalypse/ui/scenes/shop.py
import math
import random

import pygame

from capycalypse import config
from capycalypse.ui import assets, theme
from capycalypse.ui.scenes.scene import Scene
from capycalypse.ui.skins import SKINS

# Taille et position des cartes (calibrées pour afficher les 5 paliers côte à côte proprement)
CARD_W = 224
CARD_H = 340
CARD_GAP = 16
CARD_Y = 186


class ShopScene(Scene):
    """Boutique : dépenser ses pièces par paliers pour débloquer et équiper un skin (T44)."""

    def __init__(self, app):
        super().__init__(app)
        self.skins = list(SKINS)                                    # Les identifiants dans l'ordre des paliers
        self.selected = self._current_index()                       # On commence sur le skin déjà porté
        self.message = ""                                           # Texte affiché sous les cartes
        self.message_color = theme.CREAM
        self.time = 0.0                                             # Temps écoulé, pour animer les capybaras

        self.title_font = pygame.font.Font(None, 72)
        self.font = pygame.font.Font(None, 34)
        self.tier_font = pygame.font.Font(None, 22)
        self.hint_font = pygame.font.Font(None, 24)

        # Même décor que le menu, assombri par un voile + braises animées
        self.bg_image = assets.image("menu_bg.png", (config.WIDTH, config.HEIGHT))
        self.veil = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        self.veil.fill((12, 6, 12, 228))
        self._embers = self._create_embers(24)

        self.card_rects = self._build_card_rects()
        self._back_rect = pygame.Rect(24, 24, 148, 42)              # Bouton Retour cliquable à la souris

    def _create_embers(self, count):
        """Particules de braises flottantes cohérentes avec le menu principal."""
        rng = random.Random(44)
        return [
            {
                "x": rng.uniform(0, config.WIDTH),
                "y": rng.uniform(0, config.HEIGHT),
                "speed": rng.uniform(22, 60),
                "size": rng.randint(2, 3),
                "phase": rng.uniform(0, math.tau),
                "color": rng.choice([(255, 210, 72), (255, 134, 34), (196, 130, 255)]),
            }
            for _ in range(count)
        ]

    def _current_index(self):
        """Position du skin porté dans la liste (0 s'il n'existe pas)."""
        current = self.app.save.data["current_skin"]
        if current in self.skins:
            return self.skins.index(current)
        return 0

    def _build_card_rects(self):
        """Calcule les rectangles des cartes, côte à côte et centrées."""
        count = len(self.skins)
        total_w = count * CARD_W + (count - 1) * CARD_GAP
        x = (config.WIDTH - total_w) // 2
        return [pygame.Rect(x + i * (CARD_W + CARD_GAP), CARD_Y, CARD_W, CARD_H) for i in range(count)]

    def _go_menu(self):
        from capycalypse.ui.scenes.menu import MenuScene            # Import ici : évite l'import circulaire
        self.app.change_scene(MenuScene(self.app))

    def update(self, dt):
        self.time += dt
        for ember in self._embers:
            ember["y"] -= ember["speed"] * dt
            ember["x"] += math.sin(self.time * 1.8 + ember["phase"]) * 16 * dt
            if ember["y"] < -8:
                ember["y"] = config.HEIGHT + 8

    def handle_event(self, event):
        # Souris : survoler pour sélectionner, cliquer pour valider ou revenir au menu
        if event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self.card_rects):
                if rect.collidepoint(event.pos) and i != self.selected:
                    self.select(i)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._back_rect.collidepoint(event.pos):
                self._go_menu()
                return
            for i, rect in enumerate(self.card_rects):
                if rect.collidepoint(event.pos):
                    self.select(i)
                    self.choose()

        # Clavier
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RIGHT:                         # Flèche droite : skin suivant
                self.select((self.selected + 1) % len(self.skins))
            elif event.key == pygame.K_LEFT:                        # Flèche gauche : skin précédent
                self.select((self.selected - 1) % len(self.skins))
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):    # ENTRÉE ou ESPACE : acheter ou porter
                self.choose()
            elif event.key == pygame.K_ESCAPE:                      # ÉCHAP : retour au menu
                self._go_menu()

    def select(self, index):
        """Change la carte sélectionnée et efface l'ancien message."""
        self.selected = index
        self.message = ""

    def choose(self):
        """Porte le skin sélectionné, ou l'achète s'il n'est pas encore débloqué."""
        save = self.app.save
        skin = self.skins[self.selected]
        name = SKINS[skin]["name"]
        price = SKINS[skin]["price"]

        if skin in save.data["skins"]:                              # Déjà débloqué : on le porte
            save.select_skin(skin)
            self._show(f"{name} équipé !", theme.GOLD)
        elif save.buy(skin, price):                                 # Achat réussi : on le porte tout de suite
            save.select_skin(skin)
            self.app.audio.play("powerup")
            self._show(f"{name} débloqué et équipé !", theme.GOLD)
        else:                                                       # Pas assez de pièces
            missing = price - save.data["coins"]
            self._show(f"Pas assez de pièces : il en manque {missing}", theme.RED)

    def _show(self, text, color):
        self.message = text
        self.message_color = color

    def _draw_card(self, screen, index):
        """Dessine une carte : badge de palier, capybara, nom, prix et barre de progression."""
        save = self.app.save
        skin = self.skins[index]
        info = SKINS[skin]
        rect = self.card_rects[index]
        is_selected = index == self.selected
        tier_col = info["tier_color"]

        theme.draw_panel(screen, rect, border_color=tier_col if is_selected else (118, 76, 68))
        if is_selected:                                             # Contour lumineux sur la carte sélectionnée
            pygame.draw.rect(screen, theme.GOLD, rect, width=3, border_radius=14)

        # Badge de palier en haut de la carte
        badge_rect = pygame.Rect(rect.centerx - 64, rect.y + 14, 128, 24)
        pygame.draw.rect(screen, (36, 24, 34), badge_rect, border_radius=6)
        pygame.draw.rect(screen, tier_col, badge_rect, width=1, border_radius=6)
        theme.draw_text_shadow(screen, self.tier_font, info["tier"], tier_col, badge_rect.center, offset=(1, 1))

        # Le capybara : animé sur la carte sélectionnée
        frames = info["frames"]
        frame = int(self.time * 6) % len(frames) if is_selected else 0
        sprite = assets.image(frames[frame], (156, 117))
        screen.blit(sprite, sprite.get_rect(center=(rect.centerx, rect.y + 122)))

        theme.draw_text_shadow(screen, self.font, info["name"], theme.CREAM, (rect.centerx, rect.y + 212))

        # En bas de la carte : équipé, débloqué ou prix + barre de progression
        status_y = rect.y + 262
        if skin == save.data["current_skin"]:
            theme.draw_text_shadow(screen, self.font, "Équipé", theme.GOLD, (rect.centerx, status_y))
        elif skin in save.data["skins"]:
            theme.draw_text_shadow(screen, self.font, "Débloqué", theme.MUTED, (rect.centerx, status_y))
        else:
            price = info["price"]
            coins = save.data["coins"]
            can_buy = coins >= price
            color = theme.GOLD if can_buy else theme.CREAM
            text_rect = theme.draw_text_shadow(screen, self.font, str(price), color, (rect.centerx + 16, status_y))
            coin = assets.image("coin_0.png", (28, 28))
            screen.blit(coin, (text_rect.x - 36, text_rect.centery - 14))

            # Barre de progression d'achat vers ce palier
            bar_w = rect.width - 36
            bar_x = rect.x + 18
            bar_y = rect.y + 296
            ratio = min(1.0, coins / price) if price > 0 else 1.0
            pygame.draw.rect(screen, (38, 28, 36), (bar_x, bar_y, bar_w, 10), border_radius=5)
            if ratio > 0:
                fill_col = theme.GOLD if can_buy else tier_col
                pygame.draw.rect(screen, fill_col, (bar_x, bar_y, max(6, int(bar_w * ratio)), 10), border_radius=5)
            prog_txt = "Déblocable !" if can_buy else f"{coins} / {price}"
            theme.draw_text_shadow(screen, self.tier_font, prog_txt, theme.GOLD if can_buy else theme.MUTED, (rect.centerx, bar_y + 22), offset=(1, 1))

    def draw(self, screen):
        # 1. Le décor du menu, assombri + braises animées
        screen.blit(self.bg_image, (0, 0))
        screen.blit(self.veil, (0, 0))
        for ember in self._embers:
            pygame.draw.rect(screen, ember["color"], (round(ember["x"]), round(ember["y"]), ember["size"], ember["size"]))

        # 2. Bouton Retour cliquable en haut à gauche
        theme.draw_button(screen, self.hint_font, "Retour", self._back_rect, selected=False)

        # 3. Le titre et les pièces du joueur
        cx = config.WIDTH // 2
        theme.draw_text_shadow(screen, self.title_font, "BOUTIQUE", theme.ORANGE, (cx, 66), offset=(3, 4))
        coins = self.app.save.data["coins"]
        text_rect = theme.draw_text_shadow(screen, self.font, f"Tes pièces : {coins}", theme.GOLD, (cx + 18, 128))
        coin_frame = int(self.time * 7) % 4
        screen.blit(assets.image(f"coin_{coin_frame}.png", (30, 30)), (text_rect.x - 38, text_rect.centery - 15))

        # 4. Les cartes des 5 paliers
        for i in range(len(self.skins)):
            self._draw_card(screen, i)

        # 5. Le message (achat réussi, pas assez de pièces...)
        if self.message:
            theme.draw_text_shadow(screen, self.font, self.message, self.message_color, (cx, 578))

        # 6. Les aides clavier
        hints = [("GAUCHE / DROITE", "Choisir"), ("ENTRÉE", "Acheter / Équiper"), ("ÉCHAP", "Menu"), ("M", "Son")]
        theme.draw_hints_bar(screen, self.hint_font, hints)
