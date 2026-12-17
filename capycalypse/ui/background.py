# capycalypse/ui/background.py
import pygame
from capycalypse import config
from capycalypse.ui import assets

# Association entre le nom du monde (world.stage) et son image de fond (T34)
STAGE_IMAGES = {
    "earth": "bg_earth.png",    # Terre en ruines
    "sky": "bg_sky.png",        # Ciel et nuages
    "space": "bg_space.png",    # Univers et étoiles
}

FADE_DURATION = 1.0             # Durée du fondu entre deux décors, en secondes


class ScrollingBackground:
    def __init__(self, image, speed_factor=0.5):
        # Appelé une fois, quand on crée le fond
        self.image = image                                  # L'image à faire défiler
        self.offset = 0                                     # Décalage vers la gauche, en pixels, commence a 0 (à gauche de l'écran)
        self.speed_factor = speed_factor                    # Le fond va moins vite que le jeu : 0.5 = 2× moins vite que les obstacles (profondeur)

    # Appelé a chaque image (60x par seconde) pour calculer le décalage.
    def update(self, dt, scroll_speed):
        self.offset += scroll_speed * self.speed_factor * dt # Combien le fond glisse
        self.offset %= self.image.get_width()               # Revient à 0 : boucle infinie

    # Appelé à chaque image, après update
    def draw(self, screen):
        # Avec offset = 300 → x = -300 : les 300 premiers pixels de l'image sont cachés
        x = -self.offset
        while x < screen.get_width():                       # Recolle l'image jusqu'à couvrir l'écran
            screen.blit(self.image, (x, 0))                 # "blit" coller l'image sur l'écran
            x += self.image.get_width()                     # L'image suivante se colle juste à droite


class EvolvingBackground:
    """Gère les 3 décors (Terre → ciel → univers) et fait un fondu en 1 seconde (T34)."""

    def __init__(self, speed_factor=0.5, fade_duration=FADE_DURATION):
        # Charge les 3 images de fond à la taille de l'écran et les stocke par nom de monde
        size = (config.WIDTH, config.HEIGHT)
        self.backgrounds = {
            stage: ScrollingBackground(assets.image(filename, size).copy(), speed_factor)
            for stage, filename in STAGE_IMAGES.items()
        }
        self.current_stage = "earth"                        # Monde actuellement affiché
        self.next_stage = None                              # Monde vers lequel on est en train de fondre
        self.fade_timer = 0.0                               # Temps écoulé depuis le début du fondu
        self.fade_duration = fade_duration                  # Durée totale du fondu (1 seconde)

    def update(self, dt, scroll_speed, stage=None):
        """Fait défiler le fond actif et gère la transition en fondu si le monde change."""
        # Si la logique annonce un nouveau monde, on démarre le fondu vers ce monde
        if stage is not None and stage != self.current_stage and stage != self.next_stage:
            if stage in self.backgrounds:
                self.next_stage = stage
                self.fade_timer = 0.0

        # Le fond actuel continue toujours de défiler
        self.backgrounds[self.current_stage].update(dt, scroll_speed)

        # Si un fondu est en cours, le nouveau fond défile aussi et devient de plus en plus opaque
        if self.next_stage is not None:
            self.backgrounds[self.next_stage].update(dt, scroll_speed)
            self.fade_timer += dt
            if self.fade_timer >= self.fade_duration:
                # Fondu terminé : le nouveau fond remplace l'ancien à 100 % d'opacité
                self.current_stage = self.next_stage
                self.backgrounds[self.current_stage].image.set_alpha(255)
                self.next_stage = None
                self.fade_timer = 0.0

    def draw(self, screen):
        """Dessine le décor actuel, puis le nouveau par-dessus avec transparence progressive."""
        # 1. Toujours dessiner le fond actuel en dessous (100 % opaque)
        current_bg = self.backgrounds[self.current_stage]
        current_bg.image.set_alpha(255)
        current_bg.draw(screen)

        # 2. Si un changement de monde est en cours, dessiner le nouveau fond en transparence (0 → 255)
        if self.next_stage is not None:
            ratio = min(1.0, self.fade_timer / self.fade_duration)
            alpha = int(255 * ratio)                        # 0 = invisible, 255 = complètement visible
            next_bg = self.backgrounds[self.next_stage]
            next_bg.image.set_alpha(alpha)
            next_bg.draw(screen)


def make_placeholder_background():
    """Fond de test : ciel orange + immeubles gris (en attendant les vrais graphismes de T30)."""
    image = pygame.Surface((config.WIDTH, config.HEIGHT))
    image.fill((255, 122, 26))                                         # Ciel orange
    x = 0
    for h in [300, 420, 250, 380, 460, 280, 350, 400]:
        pygame.draw.rect(image, (70, 62, 64), (x, config.HEIGHT - h, 150, h))   # Un immeuble
        x += 160
    return image
