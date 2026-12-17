# capycalypse/ui/scenes/menu.py
import math

import pygame

from capycalypse import config
from capycalypse.logic.player import Player
from capycalypse.ui import assets, theme
from capycalypse.ui.background import EvolvingBackground
from capycalypse.ui.scenes.scene import Scene
from capycalypse.ui.trail import RainbowTrail


class MenuScene(Scene):
    """Menu principal apocalyptique : capybara animé, record et choix Jouer / Meilleur score / Quitter."""

    OPTIONS = ["Jouer", "Meilleur score", "Quitter"]                # Les choix affichés, dans l'ordre

    def __init__(self, app):
        super().__init__(app)                                       # Appelle le __init__ de Scene → self.app = app
        self.selected = 0                                           # Index du choix sélectionné (0 = "Jouer")
        self.showing_best_score = False                             # True quand l'écran du record est ouvert (T27)
        self.time = 0.0                                             # Temps écoulé pour les animations du menu

        # Polices utilisées sur l'écran d'accueil
        self.title_font = pygame.font.Font(None, 108)               # Grand titre CAPYCALYPSE
        self.subtitle_font = pygame.font.Font(None, 32)             # Sous-titre apocalyptique
        self.font = pygame.font.Font(None, 46)                      # Texte des boutons
        self.score_font = pygame.font.Font(None, 86)                # Chiffre du meilleur score
        self.info_font = pygame.font.Font(None, 36)                 # Pièces cumulées et infos
        self.hint_font = pygame.font.Font(None, 24)                 # Bandeau d'aides en bas

        # Décor parallaxe vivant + capybara en vol avec traînée arc-en-ciel
        self.background = EvolvingBackground()
        self.demo_player = Player()
        self.demo_player.x = 240
        self.demo_player.y = 330
        self.trail = RainbowTrail(length=34)

        # Pré-remplit quelques points de la traînée pour qu'elle soit visible dès la première image
        for i in range(20):
            self.demo_player.y = 330 + math.sin(i * 0.25) * 24
            self.trail.update(0.016, self.demo_player, 260)

        # Voile sombre translucide pour faire ressortir le titre et les boutons sur le décor
        self._veil = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        self._veil.fill((14, 8, 16, 125))

        # Rectangles cliquables des 3 boutons (calculés une seule fois)
        self._button_rects = self._build_button_rects()

    def _build_button_rects(self):
        """Calcule les rectangles centrés des 3 boutons du menu."""
        btn_w, btn_h = 360, 58
        start_y = 328
        gap = 74
        x = (config.WIDTH - btn_w) // 2
        return [pygame.Rect(x, start_y + i * gap, btn_w, btn_h) for i in range(len(self.OPTIONS))]

    def update(self, dt):
        """Anime le décor apocalyptique, le capybara en vol et sa traînée arc-en-ciel."""
        self.time += dt
        scroll_speed = 180                                          # Défilement calme en arrière-plan
        self.background.update(dt, scroll_speed, "earth")
        self.demo_player.y = 320 + math.sin(self.time * 2.6) * 28   # Vol doux en vague
        self.trail.update(dt, self.demo_player, scroll_speed)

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
        elif self.selected == 2:                                    # "Quitter"
            self.app.running = False                                # Arrête la boucle du jeu → ferme la fenêtre

    def _draw_header(self, screen):
        """Dessine le titre CAPYCALYPSE avec relief chaleureux et sous-titre."""
        cx = config.WIDTH // 2
        # Halo doux multi-couches derrière le titre
        glow = pygame.Surface((680, 140), pygame.SRCALPHA)
        for pad, alpha in [(0, 14), (30, 18), (65, 22)]:
            pygame.draw.ellipse(glow, (255, 110, 26, alpha), (pad, pad // 3, 680 - 2 * pad, 140 - 2 * (pad // 3)))
        screen.blit(glow, (cx - 340, 52))

        theme.draw_text_shadow(screen, self.title_font, "CAPYCALYPSE", theme.ORANGE, (cx, 118), offset=(4, 5))
        theme.draw_text_shadow(
            screen,
            self.subtitle_font,
            "L'APOCALYPSE DU CAPYBARA",
            theme.GOLD,
            (cx, 174),
            offset=(2, 2),
        )
        # Fine ligne décorative sous le sous-titre
        pygame.draw.line(screen, theme.ORANGE, (cx - 170, 198), (cx + 170, 198), 2)

    def _draw_capybara_mascot(self, screen):
        """Dessine le capybara animé et sa traînée arc-en-ciel à gauche du menu."""
        self.trail.draw(screen)
        frame = int(self.time * 8) % 2
        sprite = assets.image(f"capybara_{frame}.png", (int(self.demo_player.width), int(self.demo_player.height)))
        screen.blit(sprite, (round(self.demo_player.x), round(self.demo_player.y)))

    def _draw_best_score_card(self, screen):
        """Affiche la carte du meilleur score et des pièces cumulées (T27)."""
        best = self.app.save.data["best_score"]
        coins = self.app.save.data["coins"]

        panel_rect = (config.WIDTH // 2 - 270, 240, 540, 320)
        theme.draw_panel(screen, panel_rect, border_color=theme.GOLD)

        cx = config.WIDTH // 2
        theme.draw_text_shadow(screen, self.font, "MEILLEUR SCORE", theme.GOLD, (cx, 294))
        theme.draw_text_shadow(screen, self.score_font, f"{best} m", theme.CREAM, (cx, 378), offset=(3, 4))

        # Ligne des pièces avec le sprite animé de pièce
        coin_frame = int(self.time * 7) % 4
        coin_img = assets.image(f"coin_{coin_frame}.png", (32, 32))
        coins_surf = self.info_font.render(f"Pièces cumulées : {coins}", True, theme.GOLD)
        total_w = 32 + 10 + coins_surf.get_width()
        start_x = cx - total_w // 2
        screen.blit(coin_img, (start_x, 444))
        screen.blit(coins_surf, (start_x + 42, 448))

        theme.draw_text_shadow(
            screen,
            self.hint_font,
            "Appuie sur ENTRÉE, ESPACE ou ÉCHAP pour revenir",
            theme.MUTED,
            (cx, 524),
        )

    def draw(self, screen):
        # 1. Décor apocalyptique vivant + voile sombre pour la lisibilité
        self.background.draw(screen)
        screen.blit(self._veil, (0, 0))

        # 2. Capybara volant avec sa traînée (derrière le panneau central)
        self._draw_capybara_mascot(screen)

        # 3. En-tête CAPYCALYPSE
        self._draw_header(screen)

        # 4. Soit la carte du record, soit le panneau des 3 boutons
        if self.showing_best_score:
            self._draw_best_score_card(screen)
        else:
            panel_rect = (config.WIDTH // 2 - 220, 290, 440, 315)
            theme.draw_panel(screen, panel_rect, border_color=theme.ORANGE)

            for i, (label, rect) in enumerate(zip(self.OPTIONS, self._button_rects)):
                theme.draw_button(screen, self.font, label, rect, selected=(i == self.selected))

            # Petit rappel discret du record et des pièces en bas du panneau
            best = self.app.save.data["best_score"]
            coins = self.app.save.data["coins"]
            summary = f"Record : {best} m   ·   Pièces : {coins}"
            theme.draw_text_shadow(screen, self.hint_font, summary, theme.MUTED, (config.WIDTH // 2, 578))

        # 5. Bandeau d'aides en bas de l'écran (même style que l'intro)
        hints = [
            ("FLÈCHES", "Choisir"),
            ("ENTRÉE", "Valider"),
            ("M", "Son"),
        ]
        theme.draw_hints_bar(screen, self.hint_font, hints)
