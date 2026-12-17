import pygame

from capycalypse.ui.scenes.scene import Scene
from capycalypse import config

# Classe pour l'écran de fin de jeu (Game Over)
class GameOverScene(Scene):

    # Tableau des 3 options pour les 3 boutons
    OPTIONS = ["Rejouer", "Menu", "Quitter"]                # Les choix affichés, dans l'ordre

    def __init__(self, app, world):
        super().__init__(app)
        self.world = world
        self.font = pygame.font.Font(None, 64)
        self.selected = 0

    # Ecouter les touches pressées sur le clavier
    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:                            # On ne réagit qu'aux touches appuyées
            return
        if event.key == pygame.K_DOWN:                              # Flèche bas : choix suivant
            self.selected = (self.selected + 1) % len(self.OPTIONS) # % : après le dernier, revient au premier car OPTIONS vaut 3
        elif event.key == pygame.K_UP:                              # Flèche haut : choix précédent
            self.selected = (self.selected - 1) % len(self.OPTIONS) # % : avant le premier, va au dernier
        elif event.key == pygame.K_RETURN:                          # ENTRÉE : valide le choix
            self.choose()

    # Choisir les options
    def choose(self):
        if self.selected == 0:                                      # "Rejouer"
            from capycalypse.ui.scenes.play import PlayScene
            self.app.change_scene(PlayScene(self.app))
        elif self.selected == 1:                                    # Retour au menu
            from capycalypse.ui.scenes.menu import MenuScene
            self.app.change_scene(MenuScene(self.app))
        elif self.selected == 2:                                    # "Quitter"
            self.app.running = False                                # Arrête la boucle du jeu → ferme la fenêtre

    # Dessiner à l'écran
    def draw(self, screen):
        screen.fill((28, 23, 24))                                   # Fond gris très foncé
        meters = int(self.world.distance_px / config.PIXELS_PER_METER)   # Pixels en mètres
        self.text(screen, "Game Over", 140, (232, 38, 43))          # Titre rouge
        self.text(screen, f"Score : {meters} m", 210, (255, 255, 255))   # Score en blanc
        for i, option in enumerate(self.OPTIONS):                   # enumerate donne l'index (i) ET le texte
            color = (255, 210, 63) if i == self.selected else (255, 255, 255)   # Jaune si sélectionné, sinon blanc
            self.text(screen, option, 320 + i * 80, color)          # Un choix tous les 80 px

    def text(self, screen, message, y, color):
        image = self.font.render(message, True, color)              # Transforme le texte en image
        screen.blit(image, image.get_rect(center=(config.WIDTH // 2, y)))   # Centré horizontalement


