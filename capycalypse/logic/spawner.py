import math
import random

from capycalypse import config
from capycalypse.logic.obstacles import AtomicBomb, Bird, Laser, LaserDrone, Meteor, Missile

# Déblocage des obstacles : (score en mètres, classe), du plus facile au plus difficile
UNLOCKS = [
    (0, Bird),
    (100, Missile),
    (200, Meteor),
    (350, AtomicBomb),
    (500, Laser),
    (1000, LaserDrone),
]


def available_obstacles(score):
    # On garde seulement les obstacles dont le palier est atteint
    return [obstacle_class for meters, obstacle_class in UNLOCKS if score >= meters]


def max_gap(score):
    # L'écart maximal diminue avec le score, sans descendre sous MIN_GAP
    return max(config.MIN_GAP, config.MAX_GAP - config.GAP_SHRINK * score)


class Spawner:
    def __init__(self, rng=None):
        # Générateur de hasard (dans les tests : random.Random(42) pour avoir toujours le même hasard)
        if rng is None:
            rng = random.Random()
        self.rng = rng

        # Distance (en pixels) à parcourir avant le prochain obstacle
        # Au début on attend l'écart max pour laisser le temps au joueur
        self.distance_until_next = config.MAX_GAP

    def update(self, dt, world):
        # TODO : Actuellement Spawner s'occupe lui meme de rajouter un objet et ne le retourne pas
        # Serait conseillé qu'il ne s'occupe que d'envoyer
        
        # Le compteur diminue de la distance parcourue par le décor
        self.distance_until_next = self.distance_until_next - world.speed * dt

        # Compteur arrivé à 0 : nouvel obstacle + nouvel écart au hasard
        if self.distance_until_next <= 0:
            world.obstacles.append(self.create_obstacle(world.score))
            self.distance_until_next = self.rng.uniform(config.MIN_GAP, max_gap(world.score))

    def create_obstacle(self, score):
        # Choix au hasard parmi les obstacles déjà débloqués (même chance pour chacun)
        obstacle_class = self.rng.choice(available_obstacles(score))

        # Haut du sol (les obstacles ne doivent pas rentrer dedans)
        ground_top = config.HEIGHT - config.GROUND_HEIGHT

        # Chaque obstacle a sa propre façon d'apparaître
        if obstacle_class == Bird:
            # L'oiseau monte et descend de BIRD_AMPLITUDE : on garde cette marge en haut et en bas
            lowest = ground_top - config.BIRD_HEIGHT - config.BIRD_AMPLITUDE
            y = self.rng.uniform(config.BIRD_AMPLITUDE, lowest)
            return Bird(config.WIDTH, y)

        if obstacle_class == Missile:
            lowest = ground_top - config.MISSILE_HEIGHT
            y = self.rng.uniform(0, lowest)
            return Missile(config.WIDTH, y)

        if obstacle_class == Meteor:
            # Elle part à droite, dans le quart du haut...
            start_y = self.rng.uniform(0, config.HEIGHT / 4)
            # ... et vise une hauteur au hasard dans la colonne du joueur (sous son point de départ).
            # L'angle se déduit de ces 2 points : il est donc au hasard, mais elle peut toujours toucher.
            target_y = self.rng.uniform(start_y, ground_top - config.METEOR_HEIGHT)
            distance_x = config.WIDTH - config.PLAYER_X
            angle = math.atan2(target_y - start_y, distance_x)
            return Meteor(config.WIDTH, start_y, angle)

        if obstacle_class == AtomicBomb:
            # Elle tombe du haut, déjà visible, dans la moitié droite de l'écran
            x = self.rng.uniform(config.WIDTH / 2, config.WIDTH - config.BOMB_WIDTH)
            return AtomicBomb(x)

        if obstacle_class == Laser:
            # Rayon sur toute la largeur, à une hauteur au hasard au-dessus du sol
            lowest = ground_top - config.LASER_HEIGHT
            y = self.rng.uniform(0, lowest)
            return Laser(config.WIDTH, y)

        # Sinon : drone laser, tout en haut de l'écran, avec un passage à une hauteur au hasard
        highest = config.DRONE_HEIGHT + 50  # au moins 50 px de rayon au-dessus du passage
        lowest = ground_top - config.DRONE_BASE_HEIGHT - config.DRONE_GAP_HEIGHT - 50  # idem au-dessus de la base
        gap_y = self.rng.uniform(highest, lowest)
        return LaserDrone(config.WIDTH, 0, gap_y)
