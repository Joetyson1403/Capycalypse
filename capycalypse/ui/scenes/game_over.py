# capycalypse/ui/scenes/game_over.py
import math

import pygame

from capycalypse import config
from capycalypse.ui import assets, theme
from capycalypse.ui.background import EvolvingBackground
from capycalypse.ui.scenes.scene import Scene
from capycalypse.ui.skins import has_affordable_locked_skin


class GameOverScene(Scene):
    """Écran de fin de partie stylisé : affiche score, pièces, record et propose Rejouer / Menu / Quitter."""

    OPTIONS = ["Rejouer", "Menu", "Quitter"]                        # Les choix affichés, dans l'ordre

    def __init__(self, app, world):
        super().__init__(app)
        self.world = world                                          # La partie terminée (score et pièces)
        self.time = 0.0                                             # Temps écoulé pour les animations légères

        # Polices de l'écran de fin
        self.title_font = pygame.font.Font(None, 92)                # Grand titre GAME OVER
        self.score_font = pygame.font.Font(None, 64)                # Score mis en valeur
        self.font = pygame.font.Font(None, 44)                      # Texte des boutons
        self.info_font = pygame.font.Font(None, 36)                 # Record et pièces
        self.hint_font = pygame.font.Font(None, 24)                 # Bandeau d'aides en bas

        self.selected = 0                                           # Index du choix sélectionné (0 = "Rejouer")

        # Enregistre le score (renvoie True si nouveau record) et cumule les pièces (T27)
        self.new_record = app.save.submit_score(world.score)
        app.save.data["coins"] += world.coins_collected             # Ajoute les pièces de la partie au total
        app.save.save()                                             # Écrit le total dans le fichier JSON

        # Fond apocalyptique ralenti (reprend le monde où la partie s'est terminée) + voile sombre
        self.background = EvolvingBackground()
        self.background.current_stage = getattr(world, "stage", "earth")
        self._veil = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        self._veil.fill((22, 8, 12, 165))

        # Rectangles cliquables des 3 boutons
        self._button_rects = self._build_button_rects()

    def _build_button_rects(self):
        """Calcule les rectangles centrés des 3 boutons de fin de partie."""
        btn_w, btn_h = 340, 54
        start_y = 398
        gap = 68
        x = (config.WIDTH - btn_w) // 2
        return [pygame.Rect(x, start_y + i * gap, btn_w, btn_h) for i in range(len(self.OPTIONS))]

    def update(self, dt):
        """Fait défiler très lentement le décor derrière le panneau de fin."""
        self.time += dt
        self.background.update(dt, 70, self.background.current_stage)

    # Écouter les touches pressées sur le clavier (et les clics souris)
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self._button_rects):
                if rect.collidepoint(event.pos):
                    self.selected = i
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self._button_rects):
                if rect.collidepoint(event.pos):
                    self.selected = i
                    self.choose()
                    return

        if event.type != pygame.KEYDOWN:                            # On ne réagit qu'aux touches appuyées
            return
        if event.key == pygame.K_DOWN:                              # Flèche bas : choix suivant
            self.selected = (self.selected + 1) % len(self.OPTIONS)
        elif event.key == pygame.K_UP:                              # Flèche haut : choix précédent
            self.selected = (self.selected - 1) % len(self.OPTIONS)
        elif event.key == pygame.K_RETURN:                          # ENTRÉE uniquement (évite un relancement involontaire avec ESPACE)
            self.choose()
        elif event.key == pygame.K_r:                               # R : raccourci pour "Rejouer"
            self.selected = 0
            self.choose()
        elif event.key == pygame.K_ESCAPE:                          # ÉCHAP : raccourci pour "Menu"
            self.selected = 1
            self.choose()

    # Choisir les options
    def choose(self):
        if self.selected == 0:                                      # "Rejouer"
            from capycalypse.ui.scenes.play import PlayScene        # Import ici : évite l'import circulaire
            self.app.change_scene(PlayScene(self.app))              # Relance une nouvelle partie
        elif self.selected == 1:                                    # "Menu"
            from capycalypse.ui.scenes.menu import MenuScene        # Import ici : évite l'import circulaire
            self.app.change_scene(MenuScene(self.app))              # Retour au menu
        elif self.selected == 2:                                    # "Quitter"
            self.app.running = False                                # Arrête la boucle du jeu → ferme la fenêtre

    # Dessiner à l'écran
    def draw(self, screen):
        # 1. Décor ralenti + voile rouge sombre
        self.background.draw(screen)
        screen.blit(self._veil, (0, 0))

        cx = config.WIDTH // 2

        # 2. Titre GAME OVER avec halo rouge doux
        glow = pygame.Surface((580, 120), pygame.SRCALPHA)
        for pad, alpha in [(0, 16), (30, 20), (60, 24)]:
            pygame.draw.ellipse(glow, (235, 42, 42, alpha), (pad, pad // 3, 580 - 2 * pad, 120 - 2 * (pad // 3)))
        screen.blit(glow, (cx - 290, 36))
        theme.draw_text_shadow(screen, self.title_font, "GAME OVER", theme.RED, (cx, 96), offset=(4, 5))

        # 3. Carte des statistiques de la partie
        stats_rect = (cx - 290, 154, 580, 200)
        border = theme.GOLD if self.new_record else theme.RED
        theme.draw_panel(screen, stats_rect, border_color=border)

        # Score en mètres bien visible
        theme.draw_text_shadow(screen, self.score_font, f"{self.world.score} m", theme.CREAM, (cx, 206), offset=(3, 3))

        # Pièces ramassées avec sprite animé
        coin_frame = int(self.time * 7) % 4
        coin_img = assets.image(f"coin_{coin_frame}.png", (30, 30))
        coins_txt = self.info_font.render(f"+{self.world.coins_collected} pièces", True, theme.GOLD)
        total_w = 30 + 10 + coins_txt.get_width()
        screen.blit(coin_img, (cx - total_w // 2, 246))
        screen.blit(coins_txt, (cx - total_w // 2 + 40, 249))

        # Badge doré si record battu, sinon rappel du record actuel
        if self.new_record:
            pulse = (math.sin(self.time * 5.0) + 1) / 2
            badge_col = theme.GOLD if pulse > 0.35 else (255, 240, 150)
            rect = theme.draw_text_shadow(screen, self.info_font, "NOUVEAU RECORD !", badge_col, (cx, 314))
            # Petits losanges dorés de part et d'autre (évite les caractères Unicode manquants)
            for dx in (rect.left - 20, rect.right + 20):
                pygame.draw.polygon(screen, badge_col, [(dx, 306), (dx + 7, 314), (dx, 322), (dx - 7, 314)])
        else:
            best = self.app.save.data["best_score"]
            theme.draw_text_shadow(screen, self.info_font, f"Meilleur score : {best} m", theme.MUTED, (cx, 314))

        # 4. Indique si un nouveau skin peut être acheté en boutique
        if has_affordable_locked_skin(self.app.save.data):
            theme.draw_text_shadow(
                screen,
                self.hint_font,
                "Nouveau skin disponible dans la Boutique !",
                theme.GOLD,
                (cx, 376),
            )

        # 5. Boutons Rejouer / Menu / Quitter
        for i, (option, rect) in enumerate(zip(self.OPTIONS, self._button_rects)):
            theme.draw_button(screen, self.font, option, rect, selected=(i == self.selected))

        # 6. Bandeau d'aides clavier en bas
        hints = [
            ("ENTRÉE", "Valider"),
            ("R", "Rejouer"),
            ("ÉCHAP", "Menu"),
            ("M", "Son"),
        ]
        theme.draw_hints_bar(screen, self.hint_font, hints)

    # Écrit un texte centré horizontalement, à la hauteur y (conservé pour compatibilité)
    def text(self, screen, message, y, color, font=None):
        used_font = font or self.font
        theme.draw_text_shadow(screen, used_font, message, color, (config.WIDTH // 2, y))
