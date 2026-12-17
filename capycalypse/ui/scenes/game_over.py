import pygame

from capycalypse import config
from capycalypse.ui.scenes.scene import Scene


class GameOverScene(Scene):
    """Écran de fin de partie : affiche le score, le record et propose Rejouer / Menu / Quitter."""

    OPTIONS = ["Rejouer", "Menu", "Quitter"]                        # Les choix affichés, dans l'ordre

    def __init__(self, app, world):
        super().__init__(app)
        self.world = world                                          # La partie terminée (score et pièces)
        self.title_font = pygame.font.Font(None, 76)                # Police par défaut (None), taille 76 : le titre
        self.font = pygame.font.Font(None, 56)                      # Taille 56 : les choix
        self.info_font = pygame.font.Font(None, 44)                 # Taille 44 : le score et le record
        self.selected = 0                                           # Index du choix sélectionné (0 = "Rejouer")

        # Enregistre le score (renvoie True si nouveau record) et cumule les pièces (T27)
        self.new_record = app.save.submit_score(world.score)
        app.save.data["coins"] += world.coins_collected             # Ajoute les pièces de la partie au total
        app.save.save()                                             # Écrit le total dans le fichier JSON

    # Écouter les touches pressées sur le clavier
    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:                            # On ne réagit qu'aux touches appuyées
            return
        if event.key == pygame.K_DOWN:                              # Flèche bas : choix suivant
            self.selected = (self.selected + 1) % len(self.OPTIONS) # % : après le dernier, revient au premier car OPTIONS vaut 3
        elif event.key == pygame.K_UP:                              # Flèche haut : choix précédent
            self.selected = (self.selected - 1) % len(self.OPTIONS) # % : avant le premier, va au dernier
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):        # ENTRÉE ou ESPACE : valide le choix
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
        screen.fill((28, 23, 24))                                   # Fond gris très foncé
        self.text(screen, "Game Over", 110, (232, 38, 43), self.title_font)   # Titre rouge
        self.text(
            screen,
            f"Score : {self.world.score} m   ·   Pièces : {self.world.coins_collected}",
            185,
            (255, 255, 255),                                        # Score et pièces en blanc
            self.info_font,
        )

        if self.new_record:                                         # Record battu : message en jaune (T27)
            self.text(screen, "Nouveau record !", 240, (255, 210, 63), self.info_font)
        else:                                                       # Sinon : rappelle le record en gris
            best = self.app.save.data["best_score"]
            self.text(screen, f"Meilleur score : {best} m", 240, (185, 185, 195), self.info_font)

        for i, option in enumerate(self.OPTIONS):                   # enumerate donne l'index (i) ET le texte
            color = (255, 210, 63) if i == self.selected else (255, 255, 255)   # Jaune si sélectionné, sinon blanc
            self.text(screen, option, 355 + i * 80, color, self.font)   # Un choix tous les 80 px

    # Écrit un texte centré horizontalement, à la hauteur y
    def text(self, screen, message, y, color, font=None):
        used_font = font or self.font                               # Si aucune police n'est donnée : celle des choix
        image = used_font.render(message, True, color)              # Transforme le texte en image (True = bords lisses)
        screen.blit(image, image.get_rect(center=(config.WIDTH // 2, y)))   # Centré horizontalement
