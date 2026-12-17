# capycalypse/ui/scenes/shop.py
import pygame

from capycalypse import config
from capycalypse.ui import assets, theme
from capycalypse.ui.scenes.scene import Scene
from capycalypse.ui.skins import SKINS

# Taille et position des cartes (une carte par skin)
CARD_W = 260
CARD_H = 310
CARD_GAP = 24
CARD_Y = 200


class ShopScene(Scene):
    """Boutique : dépenser ses pièces pour débloquer un skin, puis choisir celui à porter (T44)."""

    def __init__(self, app):
        super().__init__(app)
        self.skins = list(SKINS)                                    # Les identifiants : "classic", "gold"...
        self.selected = self._current_index()                       # On commence sur le skin déjà porté
        self.message = ""                                           # Texte affiché sous les cartes
        self.message_color = theme.CREAM
        self.time = 0.0                                             # Temps écoulé, pour animer les capybaras

        self.title_font = pygame.font.Font(None, 72)
        self.font = pygame.font.Font(None, 38)
        self.hint_font = pygame.font.Font(None, 24)

        # Même décor que le menu, assombri par un voile
        self.bg_image = assets.image("menu_bg.png", (config.WIDTH, config.HEIGHT))
        self.veil = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        self.veil.fill((12, 6, 12, 238))

        self.card_rects = self._build_card_rects()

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

    def update(self, dt):
        self.time += dt

    def handle_event(self, event):
        # Souris : survoler pour sélectionner, cliquer pour valider
        if event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self.card_rects):
                if rect.collidepoint(event.pos) and i != self.selected:
                    self.select(i)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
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
                from capycalypse.ui.scenes.menu import MenuScene    # Import ici : évite l'import circulaire
                self.app.change_scene(MenuScene(self.app))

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
        """Dessine une carte : le capybara, le nom du skin et son état ou son prix."""
        save = self.app.save
        skin = self.skins[index]
        rect = self.card_rects[index]
        is_selected = index == self.selected

        theme.draw_panel(screen, rect, border_color=theme.GOLD if is_selected else (118, 76, 68))
        if is_selected:                                             # Contour épais sur la carte sélectionnée
            pygame.draw.rect(screen, theme.GOLD, rect, width=4, border_radius=14)

        # Le capybara : animé seulement sur la carte sélectionnée
        frames = SKINS[skin]["frames"]
        frame = int(self.time * 6) % len(frames) if is_selected else 0
        sprite = assets.image(frames[frame], (192, 144))            # 2 fois la taille de l'image d'origine
        screen.blit(sprite, sprite.get_rect(center=(rect.centerx, rect.y + 110)))

        theme.draw_text_shadow(screen, self.font, SKINS[skin]["name"], theme.CREAM, (rect.centerx, rect.y + 215))

        # En bas de la carte : équipé, débloqué ou le prix
        status_center = (rect.centerx, rect.y + 265)
        if skin == save.data["current_skin"]:
            theme.draw_text_shadow(screen, self.font, "Équipé", theme.GOLD, status_center)
        elif skin in save.data["skins"]:
            theme.draw_text_shadow(screen, self.font, "Débloqué", theme.MUTED, status_center)
        else:
            price = SKINS[skin]["price"]
            color = theme.CREAM if save.data["coins"] >= price else theme.RED   # Rouge : trop cher
            text_rect = theme.draw_text_shadow(screen, self.font, str(price), color, (rect.centerx + 18, rect.y + 265))
            coin = assets.image("coin_0.png", (32, 32))
            screen.blit(coin, (text_rect.x - 40, text_rect.centery - 17))

    def draw(self, screen):
        # 1. Le décor du menu, assombri
        screen.blit(self.bg_image, (0, 0))
        screen.blit(self.veil, (0, 0))

        # 2. Le titre et les pièces du joueur
        cx = config.WIDTH // 2
        theme.draw_text_shadow(screen, self.title_font, "BOUTIQUE", theme.ORANGE, (cx, 75), offset=(3, 4))
        coins = self.app.save.data["coins"]
        text_rect = theme.draw_text_shadow(screen, self.font, f"Tes pièces : {coins}", theme.GOLD, (cx + 20, 140))
        screen.blit(assets.image("coin_0.png", (32, 32)), (text_rect.x - 42, text_rect.centery - 17))

        # 3. Les cartes
        for i in range(len(self.skins)):
            self._draw_card(screen, i)

        # 4. Le message (achat réussi, pas assez de pièces...)
        if self.message:
            theme.draw_text_shadow(screen, self.font, self.message, self.message_color, (cx, 575))

        # 5. Les aides clavier
        hints = [("GAUCHE / DROITE", "Choisir"), ("ENTRÉE", "Acheter ou équiper"), ("ÉCHAP", "Menu")]
        theme.draw_hints_bar(screen, self.hint_font, hints)
