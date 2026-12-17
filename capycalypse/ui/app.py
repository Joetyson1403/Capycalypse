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
from capycalypse.paths import assets_dir         # Chemins compatibles dev + exécutable Store
from capycalypse.ui.audio import Audio           # Musique et effets sonores (T36)

# ---------- Constantes du fichier -----------

# Chemin de l'icône Capybara (fonctionne aussi en exécutable PyInstaller / MSIX)
ICON_PATH = assets_dir() / "images" / "icon.png"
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


def _get_refresh_rate():
    """Lit la fréquence réelle de l'écran Windows (ex. 60, 120, 144 Hz), sinon config.FPS."""
    if sys.platform != "win32":
        return config.FPS
    try:
        # Structure DEVMODE minimale pour lire dmDisplayFrequency via EnumDisplaySettingsW
        class _DevMode(ctypes.Structure):
            _fields_ = [
                ("dmDeviceName", ctypes.c_wchar * 32),
                ("dmSpecVersion", ctypes.c_ushort),
                ("dmDriverVersion", ctypes.c_ushort),
                ("dmSize", ctypes.c_ushort),
                ("dmDriverExtra", ctypes.c_ushort),
                ("dmFields", ctypes.c_uint),
                ("dmPositionX", ctypes.c_long),
                ("dmPositionY", ctypes.c_long),
                ("dmDisplayOrientation", ctypes.c_uint),
                ("dmDisplayFixedOutput", ctypes.c_uint),
                ("dmColor", ctypes.c_short),
                ("dmDuplex", ctypes.c_short),
                ("dmYResolution", ctypes.c_short),
                ("dmTTOption", ctypes.c_short),
                ("dmCollate", ctypes.c_short),
                ("dmFormName", ctypes.c_wchar * 32),
                ("dmLogPixels", ctypes.c_ushort),
                ("dmBitsPerPel", ctypes.c_uint),
                ("dmPelsWidth", ctypes.c_uint),
                ("dmPelsHeight", ctypes.c_uint),
                ("dmDisplayFlags", ctypes.c_uint),
                ("dmDisplayFrequency", ctypes.c_uint),
            ]

        dm = _DevMode()
        dm.dmSize = ctypes.sizeof(_DevMode)
        # -1 = ENUM_CURRENT_SETTINGS (mode actif de l'écran)
        if ctypes.windll.user32.EnumDisplaySettingsW(None, -1, ctypes.byref(dm)):
            if 30 <= dm.dmDisplayFrequency <= 360:
                return int(dm.dmDisplayFrequency)
    except (AttributeError, OSError):
        pass
    return config.FPS


def _snap_dt(raw_dt, refresh_rate):
    """Cale dt sur un multiple exact de 1 / refresh_rate quand VSync est verrouillé.
    Supprime les micro-variations du compositeur Windows (ex. 16,2 ms <-> 17,6 ms)
    qui font vibrer les obstacles en mouvement horizontal."""
    frame_time = 1.0 / refresh_rate
    # Si la durée mesurée correspond à 1, 2 ou 3 rafraîchissements, on prend la durée exacte
    for frames in (1, 2, 3):
        if abs(raw_dt - frames * frame_time) < frame_time * 0.35:
            return frames * frame_time
    return min(raw_dt, MAX_DT)


class App:
    def __init__(self, save_path=None):
        # 0 = plus proche voisin (pixel art toujours net, jamais de flou bilinéaire)
        os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "0")
        if sys.platform == "win32":                                            # Windows : icône barre des tâches + DPI net
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("capycalypse.jeu")
            _enable_windows_dpi_awareness()
        pygame.init()
        pygame.display.set_icon(pygame.image.load(ICON_PATH))                  # Icône Capybara dans la fenêtre du jeu
        self.vsync_enabled = False
        self.fullscreen = False                                                # True quand F11 active le plein écran
        self.refresh_rate = _get_refresh_rate()                                # Fréquence réelle de l'écran (ex. 60 Hz)
        self.screen = self._create_screen()                                    # Fenêtre nette avec VSync si disponible
        pygame.display.set_caption("Capycalypse")                              # Nom du jeu sur la fenêtre
        self.clock = pygame.time.Clock()                                       # Horloge de secours si VSync indisponible
        self.running = True
        self.scene = None                                                      # La scène affichée (menu, partie...)
        self.intro_seen = False                                                # True une fois l'intro affichée (T21)
        self.save = SaveManager(save_path)                                     # Sauvegarde JSON unique (T27)
        self.audio = Audio()                                                   # Musique et effets sonores (T36)

    def _create_screen(self):
        """Crée la fenêtre avec rendu matériel + VSync (supprime déchirures et flou en mouvement)."""
        size = (config.WIDTH, config.HEIGHT)
        # En mode test sans écran ("dummy"), on évite SCALED/vsync pour rester silencieux et rapide
        if os.environ.get("SDL_VIDEODRIVER") == "dummy":
            return pygame.display.set_mode(size)
        flags = pygame.SCALED | (pygame.FULLSCREEN if self.fullscreen else 0)
        try:
            screen = pygame.display.set_mode(size, flags, vsync=1)
            self.vsync_enabled = True
            return screen
        except pygame.error:
            # Repli si la carte graphique ou le pilote ne supporte pas SCALED/vsync
            self.vsync_enabled = False
            fallback_flags = pygame.FULLSCREEN if self.fullscreen else 0
            return pygame.display.set_mode(size, fallback_flags)

    def toggle_fullscreen(self):
        """Bascule proprement entre fenêtre 1280×720 et plein écran (touche F11)."""
        self.fullscreen = not self.fullscreen
        self.screen = self._create_screen()

    def change_scene(self, scene):
        self.scene = scene                                                     # Remplace l'écran affiché

    def handle_event(self, event):
        if event.type == pygame.QUIT:                                          # Arrête le jeu
            self.running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:         # M : coupe / remet le son, sur tous les écrans (T36)
            self.audio.toggle_mute()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:       # F11 : bascule plein écran
            self.toggle_fullscreen()
        else:
            self.scene.handle_event(event)

    def run(self):
        self.audio.play_music()                                                # Musique en boucle dès le menu (T36)
        last_time = time.perf_counter()                                        # Mesure précise à la microseconde
        while self.running:
            now = time.perf_counter()
            raw_dt = now - last_time                                           # Temps réel depuis l'image précédente
            last_time = now

            if self.vsync_enabled:
                # Calage exact sur la fréquence de l'écran : chaque image déplace les obstacles d'un pas constant
                dt = _snap_dt(raw_dt, self.refresh_rate)
            else:
                dt = min(raw_dt, MAX_DT)

            for event in pygame.event.get():
                self.handle_event(event)                                       # 1. écouter
            self.scene.update(dt)                                              # 2. calculer
            self.scene.draw(self.screen)                                       # 3. dessiner
            pygame.display.flip()                                              # Affiche (synchronisé VSync si actif)

            if not self.vsync_enabled or raw_dt < 0.25 / self.refresh_rate:
                # Sans VSync (ou si le pilote GPU ignore VSync) : cadence régulière sans déchirure excessive
                self.clock.tick_busy_loop(self.refresh_rate)
        pygame.quit()