# Imports : ordre conseillé par python 1.standard, 2.externes, 3.notre code
# 1. Bibliothèque standard
import ctypes                  # Fonctions de Windows (icône dans la barre des tâches et DPI net)
import os                      # Variables d'environnement SDL (qualité de mise à l'échelle)
import sys                     # Savoir sur quel système on est (Windows, Mac, Linux)
import time                    # Horloge haute précision (perf_counter) pour un dt régulier

from pathlib import Path       # Construire des chemins de fichiers

# 2 Bibliothèque externe
import pygame                  # Fenêtre, dessin, clavier

# 3 Notre propre code
from capycalypse import config # Nos constantes (taille, FPS...)
from capycalypse.logic.save import SaveManager   # Lit et écrit la sauvegarde (T27)

# ---------- Constantes du fichier -----------

# Chemin de l'icône Capybara : app.py → ui → capycalypse → racine, puis assets/images
ICON_PATH = Path(__file__).resolve().parent.parent.parent / "assets" / "images" / "icon.png"
MAX_DT = 0.05                  # Borne dt à 50 ms max pour éviter les sauts si la fenêtre est déplacée


def _enable_windows_dpi_awareness():
    """Empêche Windows d'étirer et flouter la fenêtre sur les écrans à 125 %, 150 %, etc."""
    if sys.platform != "win32":
        return
    try:
        # Per-Monitor DPI Aware (Windows 8.1 / 10 / 11)
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except (AttributeError, OSError):
        try:
            # Repli pour les anciennes versions de Windows
            ctypes.windll.user32.SetProcessDPIAware()
        except (AttributeError, OSError):
            pass


class App:
    def __init__(self, save_path="save.json"):
        # 0 = plus proche voisin (pixel art toujours net, jamais de flou bilinéaire)
        os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "0")
        if sys.platform == "win32":                                            # Windows : icône barre des tâches + DPI net
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("capycalypse.jeu")
            _enable_windows_dpi_awareness()
        pygame.init()
        pygame.display.set_icon(pygame.image.load(ICON_PATH))                  # Icône Capybara dans la fenêtre du jeu
        self.vsync_enabled = False
        self.screen = self._create_screen()                                    # Fenêtre nette avec VSync si disponible
        pygame.display.set_caption("Capycalypse")                              # Nom du jeu sur la fenêtre
        self.clock = pygame.time.Clock()                                       # Horloge de secours si VSync indisponible
        self.running = True
        self.scene = None                                                      # La scène affichée (menu, partie...)
        self.intro_seen = False                                                # True une fois l'intro affichée (T21)
        self.save = SaveManager(save_path)                                     # Sauvegarde JSON unique (T27)

    def _create_screen(self):
        """Crée la fenêtre avec rendu matériel + VSync (supprime déchirures et flou en mouvement)."""
        size = (config.WIDTH, config.HEIGHT)
        # En mode test sans écran ("dummy"), on évite SCALED/vsync pour rester silencieux et rapide
        if os.environ.get("SDL_VIDEODRIVER") == "dummy":
            return pygame.display.set_mode(size)
        try:
            screen = pygame.display.set_mode(size, pygame.SCALED, vsync=1)
            self.vsync_enabled = True
            return screen
        except pygame.error:
            # Repli si la carte graphique ou le pilote ne supporte pas SCALED/vsync
            self.vsync_enabled = False
            return pygame.display.set_mode(size)

    def change_scene(self, scene):
        self.scene = scene                                                     # Remplace l'écran affiché

    def run(self):
        last_time = time.perf_counter()                                        # Mesure précise à la microseconde
        while self.running:
            now = time.perf_counter()
            dt = min(now - last_time, MAX_DT)                                  # Temps écoulé depuis l'image précédente
            last_time = now

            for event in pygame.event.get():
                if event.type == pygame.QUIT:                                  # Arrête le jeu
                    self.running = False
                else:
                    self.scene.handle_event(event)                             # 1. écouter
            self.scene.update(dt)                                              # 2. calculer
            self.scene.draw(self.screen)                                       # 3. dessiner
            pygame.display.flip()                                              # Affiche (synchronisé VSync si actif)

            if not self.vsync_enabled:
                # Sans VSync : tick_busy_loop est bien plus régulier que tick() sur Windows
                self.clock.tick_busy_loop(config.FPS)
        pygame.quit()