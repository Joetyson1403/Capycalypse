import pygame

from capycalypse import config
from capycalypse.ui.scenes.scene import Scene


class GameOverScene(Scene):
    """Écran de fin de partie : affiche le score, le record et propose Rejouer / Menu / Quitter."""

    OPTIONS = ["Rejouer", "Menu", "Quitter"]

    def __init__(self, app, world):
        super().__init__(app)
        self.world = world
        self.title_font = pygame.font.Font(None, 76)
        self.font = pygame.font.Font(None, 56)
        self.info_font = pygame.font.Font(None, 44)
        self.selected = 0

        # Enregistre le score (renvoie True si nouveau record) et cumule les pièces (T27)
        self.new_record = app.save.submit_score(world.score)
        app.save.data["coins"] += world.coins_collected
        app.save.save()

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_DOWN:
            self.selected = (self.selected + 1) % len(self.OPTIONS)
        elif event.key == pygame.K_UP:
            self.selected = (self.selected - 1) % len(self.OPTIONS)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.choose()
        elif event.key == pygame.K_r:
            self.selected = 0
            self.choose()
        elif event.key == pygame.K_ESCAPE:
            self.selected = 1
            self.choose()

    def choose(self):
        if self.selected == 0:                                      # "Rejouer"
            from capycalypse.ui.scenes.play import PlayScene
            self.app.change_scene(PlayScene(self.app))
        elif self.selected == 1:                                    # "Menu"
            from capycalypse.ui.scenes.menu import MenuScene
            self.app.change_scene(MenuScene(self.app))
        elif self.selected == 2:                                    # "Quitter"
            self.app.running = False

    def draw(self, screen):
        screen.fill((28, 23, 24))
        self.text(screen, "Game Over", 110, (232, 38, 43), self.title_font)
        self.text(
            screen,
            f"Score : {self.world.score} m   ·   Pièces : {self.world.coins_collected}",
            185,
            (255, 255, 255),
            self.info_font,
        )

        if self.new_record:
            self.text(screen, "Nouveau record !", 240, (255, 210, 63), self.info_font)
        else:
            best = self.app.save.data["best_score"]
            self.text(screen, f"Meilleur score : {best} m", 240, (185, 185, 195), self.info_font)

        for i, option in enumerate(self.OPTIONS):
            color = (255, 210, 63) if i == self.selected else (255, 255, 255)
            self.text(screen, option, 355 + i * 80, color, self.font)

    def text(self, screen, message, y, color, font=None):
        used_font = font or self.font
        image = used_font.render(message, True, color)
        screen.blit(image, image.get_rect(center=(config.WIDTH // 2, y)))
