# capycalypse/ui/scenes/menu.py
import math
import random

import pygame

from capycalypse import config
from capycalypse.ui import assets, theme
from capycalypse.ui.scenes.scene import Scene


class MenuScene(Scene):
    """Menu principal illustré (écran titre CAPYCALYPSE en flammes + braises animées)."""

    OPTIONS = ["Jouer", "Meilleur score", "Boutique", "Quitter"]    # Les choix affichés, dans l'ordre

    def __init__(self, app):
        super().__init__(app)                                       # Appelle le __init__ de Scene → self.app = app
        self.selected = 0                                           # Index du choix sélectionné (0 = "Jouer")
        self.showing_best_score = False                             # True quand l'écran du record est ouvert (T27)
        self.time = 0.0                                             # Temps écoulé pour les animations du menu

        # Polices utilisées sur l'écran d'accueil
        self.font = pygame.font.Font(None, 40)                      # Texte des boutons
        self.score_font = pygame.font.Font(None, 84)                # Chiffre du meilleur score
        self.info_font = pygame.font.Font(None, 34)                 # Pièces cumulées et infos
        self.hint_font = pygame.font.Font(None, 24)                 # Bandeau d'aides en bas

        # Illustration d'écran titre CAPYCALYPSE (1280×720)
        self.bg_image = assets.image("menu_bg.png", (config.WIDTH, config.HEIGHT))

        # Braises animées qui flottent doucement devant l'illustration
        self._embers = self._create_embers(32)

        # Voile sombre utilisé uniquement lorsqu'on ouvre la carte « Meilleur score »
        self._modal_veil = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        self._modal_veil.fill((12, 6, 12, 165))

        # Rectangles cliquables des boutons (placés proprement sous le sous-titre)
        self._button_rects = self._build_button_rects()

    def _create_embers(self, count):
        """Crée des particules de braises chaudes pour rendre l'écran titre vivant."""
        rng = random.Random(2147)
        return [
            {
                "x": rng.uniform(0, config.WIDTH),
                "y": rng.uniform(0, config.HEIGHT),
                "speed": rng.uniform(28, 76),
                "size": rng.randint(2, 4),
                "phase": rng.uniform(0, math.tau),
                "color": rng.choice([(255, 210, 72), (255, 134, 34), (255, 86, 42)]),
            }
            for _ in range(count)
        ]

    def _build_button_rects(self):
        """Calcule les rectangles centrés des boutons sous le logo CAPYCALYPSE."""
        btn_w, btn_h = 340, 38
        start_y = 479
        gap = 45
        x = (config.WIDTH - btn_w) // 2
        return [pygame.Rect(x, start_y + i * gap, btn_w, btn_h) for i in range(len(self.OPTIONS))]

    def update(self, dt):
        """Fait monter doucement les braises sur l'écran titre."""
        self.time += dt
        for ember in self._embers:
            ember["y"] -= ember["speed"] * dt
            ember["x"] += math.sin(self.time * 2.0 + ember["phase"]) * 20 * dt
            if ember["y"] < -8:
                ember["y"] = config.HEIGHT + 8

    def handle_event(self, event):
        # Survol et clic souris sur les boutons (en plus du clavier)
        if event.type == pygame.MOUSEMOTION and not self.showing_best_score:
            for i, rect in enumerate(self._button_rects):
                if rect.collidepoint(event.pos):
                    self.selected = i
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.showing_best_score:
                self.showing_best_score = False
                return
            for i, rect in enumerate(self._button_rects):
                if rect.collidepoint(event.pos):
                    self.selected = i
                    self.choose()
                    return

        if event.type != pygame.KEYDOWN:                            # On ne réagit qu'aux touches appuyées
            return

        # Si l'écran "Meilleur score" est ouvert, ENTRÉE / ESPACE / ÉCHAP ramène au menu
        if self.showing_best_score:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                self.showing_best_score = False                     # Ferme l'écran du record
            return                                                  # Les flèches ne font rien sur cet écran

        if event.key == pygame.K_DOWN:                              # Flèche bas : choix suivant
            self.selected = (self.selected + 1) % len(self.OPTIONS)
        elif event.key == pygame.K_UP:                              # Flèche haut : choix précédent
            self.selected = (self.selected - 1) % len(self.OPTIONS)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):        # ENTRÉE ou ESPACE : valide le choix
            self.choose()

    def choose(self):
        if self.selected == 0:                                      # "Jouer"
            if not getattr(self.app, "intro_seen", False):
                from capycalypse.ui.scenes.intro import IntroScene  # Import ici : évite l'import circulaire
                self.app.change_scene(IntroScene(self.app))         # Lance l'intro la première fois (T21)
            else:
                from capycalypse.ui.scenes.play import PlayScene    # Import ici : évite l'import circulaire
                self.app.change_scene(PlayScene(self.app))          # Lance directement la partie ensuite
        elif self.selected == 1:                                    # "Meilleur score" (T27)
            self.showing_best_score = True                          # draw() affichera l'écran du record
        elif self.selected == 2:                                    # "Boutique" (T44)
            from capycalypse.ui.scenes.shop import ShopScene        # Import ici : évite l'import circulaire
            self.app.change_scene(ShopScene(self.app))
        elif self.selected == 3:                                    # "Quitter"
            self.app.running = False                                # Arrête la boucle du jeu → ferme la fenêtre

    def _draw_best_score_card(self, screen):
        """Affiche la carte du meilleur score et des pièces cumulées (T27)."""
        screen.blit(self._modal_veil, (0, 0))
        best = self.app.save.data["best_score"]
        coins = self.app.save.data["coins"]

        panel_rect = (config.WIDTH // 2 - 270, 210, 540, 320)
        theme.draw_panel(screen, panel_rect, border_color=theme.GOLD)

        cx = config.WIDTH // 2
        theme.draw_text_shadow(screen, self.font, "MEILLEUR SCORE", theme.GOLD, (cx, 264))
        theme.draw_text_shadow(screen, self.score_font, f"{best} m", theme.CREAM, (cx, 348), offset=(3, 4))

        # Ligne des pièces avec le sprite animé de pièce
        coin_frame = int(self.time * 7) % 4
        coin_img = assets.image(f"coin_{coin_frame}.png", (32, 32))
        coins_surf = self.info_font.render(f"Pièces cumulées : {coins}", True, theme.GOLD)
        total_w = 32 + 10 + coins_surf.get_width()
        start_x = cx - total_w // 2
        screen.blit(coin_img, (start_x, 414))
        screen.blit(coins_surf, (start_x + 42, 418))

        theme.draw_text_shadow(
            screen,
            self.hint_font,
            "Appuie sur ENTRÉE, ESPACE ou ÉCHAP pour revenir",
            theme.MUTED,
            (cx, 494),
        )

    def draw(self, screen):
        # 1. Illustration d'écran titre CAPYCALYPSE (logo en flammes + capybara jetpack)
        screen.blit(self.bg_image, (0, 0))

        # 2. Braises animées par-dessus le décor
        for ember in self._embers:
            pygame.draw.rect(screen, ember["color"], (round(ember["x"]), round(ember["y"]), ember["size"], ember["size"]))

        # 3. Soit la carte du record, soit le panneau des boutons centré sous le sous-titre
        if self.showing_best_score:
            self._draw_best_score_card(screen)
        else:
            # Panneau sombre compact qui laisse le logo et le capybara jetpack entièrement visibles
            panel_rect = (config.WIDTH // 2 - 275, 466, 550, 194)
            theme.draw_panel(screen, panel_rect, border_color=theme.ORANGE, bg_alpha=225)

            for i, (label, rect) in enumerate(zip(self.OPTIONS, self._button_rects)):
                theme.draw_button(screen, self.font, label, rect, selected=(i == self.selected))

            # Petit rappel discret du record dans le coin haut gauche
            best = self.app.save.data["best_score"]
            coins = self.app.save.data["coins"]
            badge = f"Record : {best} m   ·   Pièces : {coins}"
            badge_surf = self.hint_font.render(badge, True, theme.CREAM)
            bw = badge_surf.get_width() + 24
            box = pygame.Surface((bw, 34), pygame.SRCALPHA)
            pygame.draw.rect(box, (18, 10, 14, 185), (0, 0, bw, 34), border_radius=8)
            pygame.draw.rect(box, (*theme.ORANGE, 180), (0, 0, bw, 34), width=2, border_radius=8)
            box.blit(badge_surf, (12, 8))
            screen.blit(box, (18, 16))

        # 4. Bandeau d'aides en bas de l'écran
        hints = [
            ("FLÈCHES", "Choisir"),
            ("ENTRÉE", "Valider"),
            ("M", "Son"),
        ]
        theme.draw_hints_bar(screen, self.hint_font, hints)
