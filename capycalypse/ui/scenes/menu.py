import pygame

from capycalypse import config
from capycalypse.ui.scenes.scene import Scene


class MenuScene(Scene):
    """Menu principal : choisir Jouer, Meilleur score ou Quitter."""

    OPTIONS = ["Jouer", "Meilleur score", "Quitter"]

    def __init__(self, app):
        super().__init__(app)
        self.selected = 0
        self.showing_best_score = False
        self.title_font = pygame.font.Font(None, 84)
        self.font = pygame.font.Font(None, 64)
        self.info_font = pygame.font.Font(None, 42)
        self.hint_font = pygame.font.Font(None, 30)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return

        # Si l'écran "Meilleur score" est ouvert, ENTRÉE / ESPACE / ÉCHAP ramène au menu
        if self.showing_best_score:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                self.showing_best_score = False
            return

        if event.key == pygame.K_DOWN:
            self.selected = (self.selected + 1) % len(self.OPTIONS)
        elif event.key == pygame.K_UP:
            self.selected = (self.selected - 1) % len(self.OPTIONS)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.choose()

    def choose(self):
        if self.selected == 0:                                      # "Jouer"
            if not getattr(self.app, "intro_seen", False):
                from capycalypse.ui.scenes.intro import IntroScene
                self.app.change_scene(IntroScene(self.app))
            else:
                from capycalypse.ui.scenes.play import PlayScene
                self.app.change_scene(PlayScene(self.app))
        elif self.selected == 1:                                    # "Meilleur score" (T27)
            self.showing_best_score = True
        elif self.selected == 2:                                    # "Quitter"
            self.app.running = False

    def _draw_centered(self, screen, font, text, y, color):
        image = font.render(text, True, color)
        screen.blit(image, image.get_rect(center=(config.WIDTH // 2, y)))

    def draw(self, screen):
        screen.fill((28, 23, 24))
        self._draw_centered(screen, self.title_font, "CAPYCALYPSE", 150, (255, 122, 26))

        if self.showing_best_score:
            best = self.app.save.data["best_score"]
            coins = self.app.save.data["coins"]
            self._draw_centered(screen, self.font, "Meilleur score", 280, (255, 210, 63))
            self._draw_centered(screen, self.title_font, f"{best} m", 370, (255, 255, 255))
            self._draw_centered(screen, self.info_font, f"Pièces cumulées : {coins}", 450, (255, 210, 63))
            self._draw_centered(
                screen,
                self.hint_font,
                "Appuie sur ENTRÉE, ESPACE ou ÉCHAP pour revenir",
                570,
                (170, 165, 175),
            )
            return

        for i, text in enumerate(self.OPTIONS):
            color = (255, 210, 63) if i == self.selected else (255, 255, 255)
            self._draw_centered(screen, self.font, text, 300 + i * 80, color)

        if self.selected == 1:
            best = self.app.save.data["best_score"]
            self._draw_centered(screen, self.hint_font, f"Record actuel : {best} m", 580, (190, 185, 195))
