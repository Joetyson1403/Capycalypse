# capycalypse/ui/background.py
import random

import pygame

from capycalypse import config
from capycalypse.ui import assets

# Calques de chaque monde (du plus lointain au plus proche) : (fichier PNG, facteur de vitesse)
# Inspiré de Jetpack Joyride : le fond bouge lentement, le milieu à vitesse moyenne, et le sol à 100 %
STAGE_LAYERS = {
    "earth": [
        ("bg_earth.png", 0.15),         # Ciel apocalyptique, nuages de cendres et montagnes
        ("bg_earth_mid.png", 0.45),     # Ruines et bâtiments industriels
        ("bg_earth_ground.png", 1.0),   # Piste bétonnée avec chevrons danger jaune/noir
    ],
    "sky": [
        ("bg_sky.png", 0.15),           # Stratosphère, soleil et nuages lointains
        ("bg_sky_mid.png", 0.45),       # Gros nuages et stations météo flottantes
        ("bg_sky_ground.png", 1.0),     # Mer de nuages rapide au niveau du sol
    ],
    "space": [
        ("bg_space.png", 0.15),         # Cosmos, nébuleuses, étoiles et planètes
        ("bg_space_mid.png", 0.45),     # Satellites orbitaux et astéroïdes lointains
        ("bg_space_ground.png", 1.0),   # Passerelle spatiale lumineuse
    ],
}

# Nom affiché brièvement lors du passage dans un nouveau monde (style secteurs de Jetpack Joyride)
STAGE_LABELS = {
    "earth": ("ZONE 1 : TERRE EN RUINES", (255, 168, 72)),
    "sky": ("ZONE 2 : HAUTE ATMOSPHÈRE", (130, 218, 255)),
    "space": ("ZONE 3 : UNIVERS", (196, 152, 255)),
}

FADE_DURATION = 1.0             # Durée du fondu entre deux décors, en secondes
BANNER_DURATION = 2.4           # Durée d'affichage du bandeau de changement de zone


class ScrollingBackground:
    def __init__(self, image, speed_factor=0.5):
        # Appelé une fois, quand on crée le fond
        self.image = image                                  # L'image à faire défiler
        self.offset = 0.0                                   # Décalage vers la gauche, en pixels, commence à 0 (à gauche de l'écran)
        self.speed_factor = speed_factor                    # Le fond va moins vite que le jeu : 0.5 = 2× moins vite que les obstacles (profondeur)

    # Appelé à chaque image (60x par seconde) pour calculer le décalage.
    def update(self, dt, scroll_speed):
        self.offset += scroll_speed * self.speed_factor * dt  # Combien le fond glisse
        self.offset %= self.image.get_width()                 # Revient à 0 : boucle infinie

    # Appelé à chaque image, après update
    def draw(self, screen):
        # Arrondi au pixel entier : évite le tremblement sous-pixel et le décalage d'1 px entre les tuiles
        x = -round(self.offset)
        width = self.image.get_width()
        while x < screen.get_width():                       # Recolle l'image jusqu'à couvrir l'écran
            screen.blit(self.image, (x, 0))                 # "blit" coller l'image sur l'écran
            x += width                                      # L'image suivante se colle juste à droite


class ParallaxStage:
    """Regroupe les 3 calques parallaxe (fond, milieu, sol) d'un même monde (T34)."""

    def __init__(self, layer_specs):
        size = (config.WIDTH, config.HEIGHT)
        self.layers = [
            ScrollingBackground(assets.image(filename, size), speed_factor)
            for filename, speed_factor in layer_specs
        ]

    def update(self, dt, scroll_speed):
        """Fait défiler chaque calque à sa propre vitesse pour créer l'effet de profondeur."""
        for layer in self.layers:
            layer.update(dt, scroll_speed)

    def draw(self, screen):
        """Dessine les calques du plus lointain au plus proche."""
        for layer in self.layers:
            layer.draw(screen)


class EvolvingBackground:
    """Décor parallaxe multi-couches (Terre → ciel → univers) avec fondu et particules (T34)."""

    def __init__(self, fade_duration=FADE_DURATION):
        # Prépare les 3 mondes et leurs 3 couches parallaxe chacun
        self.stages = {
            stage: ParallaxStage(specs)
            for stage, specs in STAGE_LAYERS.items()
        }
        self.current_stage = "earth"                        # Monde actuellement affiché
        self.next_stage = None                              # Monde vers lequel on est en train de fondre
        self.fade_timer = 0.0                               # Temps écoulé depuis le début du fondu
        self.fade_duration = fade_duration                  # Durée totale du fondu (1 seconde)

        # Surface temporaire utilisée uniquement pendant le fondu pour appliquer set_alpha proprement
        self._fade_surface = pygame.Surface((config.WIDTH, config.HEIGHT))

        # Particules d'ambiance légères (braises sur Terre, vent dans le ciel, étoiles filantes dans l'espace)
        self._particles = self._create_particles(26)

        # Bandeau de changement de secteur (façon Jetpack Joyride)
        self._banner_timer = 0.0
        self._banner_stage = None
        self._banner_font = pygame.font.Font(None, 36)

    def _create_particles(self, count):
        """Crée un petit pool fixe de particules d'ambiance qui bouclent à l'écran."""
        rng = random.Random(34)
        particles = []
        for _ in range(count):
            particles.append({
                "x": rng.uniform(0, config.WIDTH),
                "y": rng.uniform(16, config.HEIGHT - config.GROUND_HEIGHT - 16),
                "speed": rng.uniform(0.75, 1.45),           # Multiplicateur de vitesse
                "size": rng.randint(2, 4),
                "vy": rng.uniform(-38, -14),                # Montée douce pour les braises
                "length": rng.randint(18, 44),              # Longueur des traînées (vent / étoiles)
            })
        return particles

    def _update_particles(self, dt, scroll_speed):
        """Fait défiler les particules d'ambiance selon le monde actif."""
        stage = self.next_stage or self.current_stage
        max_y = config.HEIGHT - config.GROUND_HEIGHT - 12

        for p in self._particles:
            if stage == "earth":
                # Braises : reculent un peu moins vite que le sol et montent doucement
                p["x"] -= scroll_speed * 0.65 * p["speed"] * dt
                p["y"] += p["vy"] * dt
                if p["y"] < 10:
                    p["y"] = max_y
            else:
                # Lignes de vent (ciel) ou poussière stellaire (espace) : filent vite vers la gauche
                p["x"] -= scroll_speed * 1.25 * p["speed"] * dt

            # Quand une particule sort à gauche, elle réapparaît à droite
            if p["x"] < -p["length"]:
                p["x"] = config.WIDTH + (p["x"] % 120)
                p["y"] = 20 + ((p["y"] * 1.37 + 73) % (max_y - 20))

    def _draw_particles(self, screen, stage):
        """Dessine les particules subtiles adaptées au monde courant."""
        if stage == "earth":
            # Petites braises chaudes (carrés pixel art)
            for p in self._particles:
                col = (255, 198, 76) if p["size"] == 2 else (255, 118, 42)
                pygame.draw.rect(screen, col, (round(p["x"]), round(p["y"]), p["size"], p["size"]))
        elif stage == "sky":
            # Fines traînées de vent blanches translucides
            overlay = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
            for p in self._particles[:14]:
                x, y = round(p["x"]), round(p["y"])
                pygame.draw.rect(overlay, (255, 255, 255, 65), (x, y, p["length"], 2))
            screen.blit(overlay, (0, 0))
        else:
            # Poussière stellaire / étoiles filantes cyan et blanches
            overlay = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
            for p in self._particles[:16]:
                x, y = round(p["x"]), round(p["y"])
                col = (170, 232, 255, 115) if p["size"] % 2 == 0 else (255, 255, 255, 130)
                pygame.draw.rect(overlay, col, (x, y, p["length"] // 2, 2))
            screen.blit(overlay, (0, 0))

    def _draw_banner(self, screen):
        """Affiche brièvement le nom du nouveau monde lors d'une transition (façon Jetpack Joyride)."""
        if self._banner_timer <= 0 or self._banner_stage not in STAGE_LABELS:
            return

        label, accent = STAGE_LABELS[self._banner_stage]
        # Fondu d'entrée (0,3 s) et de sortie (0,5 s)
        elapsed = BANNER_DURATION - self._banner_timer
        if elapsed < 0.3:
            alpha = int(255 * (elapsed / 0.3))
        elif self._banner_timer < 0.5:
            alpha = int(255 * (self._banner_timer / 0.5))
        else:
            alpha = 255

        text_surf = self._banner_font.render(label, True, (255, 255, 255))
        pad_x, pad_y = 20, 10
        w = text_surf.get_width() + pad_x * 2
        h = text_surf.get_height() + pad_y * 2

        box = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(box, (18, 16, 26, 185), (0, 0, w, h), border_radius=8)
        pygame.draw.rect(box, (*accent, 230), (0, 0, w, h), width=2, border_radius=8)
        box.blit(text_surf, (pad_x, pad_y))
        box.set_alpha(max(0, min(255, alpha)))

        screen.blit(box, (config.WIDTH - w - 24, 18))

    def update(self, dt, scroll_speed, stage=None):
        """Fait défiler le décor parallaxe et gère le fondu en 1 seconde si le monde change."""
        # Si la logique annonce un nouveau monde, on lance le fondu et le bandeau de zone
        if stage is not None and stage != self.current_stage and stage != self.next_stage:
            if stage in self.stages:
                self.next_stage = stage
                self.fade_timer = 0.0
                self._banner_stage = stage
                self._banner_timer = BANNER_DURATION

        # Le décor actuel continue toujours de défiler
        self.stages[self.current_stage].update(dt, scroll_speed)

        # Si un fondu est en cours, le nouveau décor défile aussi et devient opaque en 1 seconde
        if self.next_stage is not None:
            self.stages[self.next_stage].update(dt, scroll_speed)
            self.fade_timer += dt
            if self.fade_timer >= self.fade_duration:
                self.current_stage = self.next_stage
                self.next_stage = None
                self.fade_timer = 0.0

        # Mise à jour des particules d'ambiance et du minuteur de bandeau
        self._update_particles(dt, scroll_speed)
        if self._banner_timer > 0:
            self._banner_timer = max(0.0, self._banner_timer - dt)

    def draw(self, screen):
        """Dessine le monde actuel, puis le nouveau par-dessus en fondu (0 → 255), puis les effets."""
        # 1. Dessiner les 3 calques parallaxe du monde actuel
        self.stages[self.current_stage].draw(screen)

        # 2. Pendant une transition, dessiner le nouveau monde sur la surface temporaire avec alpha croissant
        if self.next_stage is not None:
            ratio = min(1.0, self.fade_timer / self.fade_duration)
            alpha = int(255 * ratio)                        # 0 = invisible, 255 = complètement visible
            self.stages[self.next_stage].draw(self._fade_surface)
            self._fade_surface.set_alpha(alpha)
            screen.blit(self._fade_surface, (0, 0))

        # 3. Particules d'ambiance et éventuel bandeau de nouvelle zone
        active_stage = self.next_stage if (self.next_stage and self.fade_timer > self.fade_duration * 0.5) else self.current_stage
        self._draw_particles(screen, active_stage)
        self._draw_banner(screen)


def make_placeholder_background():
    """Fond de test : ciel orange + immeubles gris (conservé pour compatibilité)."""
    image = pygame.Surface((config.WIDTH, config.HEIGHT))
    image.fill((255, 122, 26))                                         # Ciel orange
    x = 0
    for h in [300, 420, 250, 380, 460, 280, 350, 400]:
        pygame.draw.rect(image, (70, 62, 64), (x, config.HEIGHT - h, 150, h))   # Un immeuble
        x += 160
    if pygame.display.get_surface() is not None:
        return image.convert()                              # Convertit au format natif de l'écran (rendu plus fluide)
    return image
