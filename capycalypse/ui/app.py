# Imports : ordre conseillé par python 1.standard, 2.externes, 3.notre code
# 1. Bibliothèque standard
import ctypes                  # Fonctions de Windows (icône dans la barre des tâches)
import sys                     # Savoir sur quel système on est (Windows, Mac, Linux)


from pathlib import Path       # Construire des chemins de fichiers

# 2 Bibliothèque externe
import pygame                  # Fenêtre, dessin, clavier

# 3 Notre propre code
from capycalypse import config # Nos constantes (taille, FPS...)
from capycalypse.logic.save import SaveManager   # Lit et écrit la sauvegarde (T27)
from capycalypse.ui.audio import Audio           # Musique et effets sonores (T36)

# ---------- Constantes du fichier -----------

# Chemin de l'icône Capybara : app.py → ui → capycalypse → racine, puis assets/images
ICON_PATH = Path(__file__).resolve().parent.parent.parent / "assets" / "images" / "icon.png"

class App:
    def __init__(self, save_path="save.json"):
        if sys.platform == "win32":                                            # Windows : notre icône dans la barre des tâches
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("capycalypse.jeu")
        pygame.init()
        pygame.display.set_icon(pygame.image.load(ICON_PATH))                  # Icône Capybara dans la fenêtre du jeu
        self.screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))   # Taille de l'écran
        pygame.display.set_caption("Capycalypse")                              # Nom du jeu sur la fenêtre
        self.clock = pygame.time.Clock()                                       # Horloge qui limite le jeu à FPS images/s
        self.running = True
        self.scene = None                                                      # La scène affichée (menu, partie...)
        self.intro_seen = False                                                # True une fois l'intro affichée (T21)
        self.save = SaveManager(save_path)                                     # Sauvegarde JSON unique (T27)
        self.audio = Audio()                                                   # Musique et effets sonores (T36)

    def change_scene(self, scene):
        self.scene = scene                                                     # Remplace l'écran affiché

    def handle_event(self, event):
        if event.type == pygame.QUIT:                                          # Arrête le jeu
            self.running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:         # M : coupe / remet le son, sur tous les écrans (T36)
            self.audio.toggle_mute()
        else:
            self.scene.handle_event(event)

    def run(self):
        self.audio.play_music()                                                # Musique en boucle dès le menu (T36)
        while self.running:
            dt = self.clock.tick(config.FPS) / 1000                            # Temps depuis l'image précédente, en secondes
            for event in pygame.event.get():
                self.handle_event(event)                                       # 1. écouter
            self.scene.update(dt)                                              # 2. calculer
            self.scene.draw(self.screen)                                       # 3. dessiner
            pygame.display.flip()                                              # Affiche ce qu'on a dessiné
        pygame.quit()