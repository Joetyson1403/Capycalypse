import pygame

from capycalypse import config
from capycalypse.ui.scenes.scene import Scene


class MenuScene(Scene):
    """Menu principal : choisir Jouer, Meilleur score ou Quitter."""

    OPTIONS = ["Jouer", "Meilleur score", "Quitter"]                # Les choix affichés, dans l'ordre

    def __init__(self, app):
        super().__init__(app)                                       # Appelle le __init__ de Scene → self.app = app
        self.selected = 0                                           # Index du choix sélectionné (0 = "Jouer")
        self.showing_best_score = False                             # True quand l'écran du record est ouvert (T27)
        self.title_font = pygame.font.Font(None, 84)                # Police par défaut (None), taille 84 : le titre
        self.font = pygame.font.Font(None, 64)                      # Taille 64 : les choix du menu
        self.info_font = pygame.font.Font(None, 42)                 # Taille 42 : les pièces cumulées
        self.hint_font = pygame.font.Font(None, 30)                 # Taille 30 : les petites aides en bas

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:                            # On ne réagit qu'aux touches appuyées
            return

        # Si l'écran "Meilleur score" est ouvert, ENTRÉE / ESPACE / ÉCHAP ramène au menu
        if self.showing_best_score:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                self.showing_best_score = False                     # Ferme l'écran du record
            return                                                  # Les flèches ne font rien sur cet écran

        if event.key == pygame.K_DOWN:                              # Flèche bas : choix suivant
            self.selected = (self.selected + 1) % len(self.OPTIONS) # % : après le dernier, revient au premier car OPTIONS vaut 3
        elif event.key == pygame.K_UP:                              # Flèche haut : choix précédent
            self.selected = (self.selected - 1) % len(self.OPTIONS) # % : avant le premier, va au dernier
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

    # Écrit un texte centré horizontalement, à la hauteur y
    def _draw_centered(self, screen, font, text, y, color):
        image = font.render(text, True, color)                      # Transforme le texte en image (True = bords lisses)
        screen.blit(image, image.get_rect(center=(config.WIDTH // 2, y)))   # Centré horizontalement

    def draw(self, screen):
        screen.fill((28, 23, 24))                                   # Fond gris très foncé
        self._draw_centered(screen, self.title_font, "CAPYCALYPSE", 150, (255, 122, 26))   # Titre orange

        # Écran du record : remplace la liste des choix (T27)
        if self.showing_best_score:
            best = self.app.save.data["best_score"]                 # Record lu dans la sauvegarde
            coins = self.app.save.data["coins"]                     # Total des pièces de toutes les parties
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
            return                                                  # On ne dessine pas les choix du menu

        for i, text in enumerate(self.OPTIONS):                     # enumerate donne l'index (i) ET le texte
            color = (255, 210, 63) if i == self.selected else (255, 255, 255)   # Jaune si sélectionné, sinon blanc
            self._draw_centered(screen, self.font, text, 300 + i * 80, color)   # Un choix tous les 80 px

        if self.selected == 1:                                      # Sur "Meilleur score" : aperçu du record en bas
            best = self.app.save.data["best_score"]
            self._draw_centered(screen, self.hint_font, f"Record actuel : {best} m", 580, (190, 185, 195))
