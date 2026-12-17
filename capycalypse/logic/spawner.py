import math
import random

from capycalypse import config
from capycalypse.logic.coin import Coin
from capycalypse.logic.obstacles import AtomicBomb, Bird, Laser, LaserDrone, Meteor, Missile
from capycalypse.logic.powerups import DoubleCoins, Magnet, Shield

# Les bonus qui peuvent apparaître (même chance pour chacun)
POWERUP_TYPES = [Shield, DoubleCoins, Magnet]

# Déblocage des obstacles : (score en mètres, classe), progression logique sur les 3 mondes
UNLOCKS = [
    (0, Bird),            # Début sur Terre : prise en main avec les oiseaux
    (150, Missile),       # Terre : premiers missiles avec alerte clignotante
    (350, Meteor),        # Terre : météorites en diagonale
    (600, AtomicBomb),    # Terre : bombes atomiques en chute libre
    (950, Laser),         # Arrivée dans le Ciel : lasers horizontaux
    (1400, LaserDrone),   # Ciel → Univers : drones laser à double rayon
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

        # Deuxième compteur (T22) : distance avant le prochain groupe de pièces.
        # None = aucun groupe prévu pour l'instant (on attend le prochain obstacle).
        self.distance_until_coins = None

        # Troisième compteur (T32) : temps (en secondes) avant le prochain bonus
        self.time_until_powerup = self.rng.uniform(config.POWERUP_MIN_TIME, config.POWERUP_MAX_TIME)

    def update(self, dt, world):
        # TODO : Actuellement Spawner s'occupe lui meme de rajouter un objet et ne le retourne pas
        # Serait conseillé qu'il ne s'occupe que d'envoyer

        # Le compteur diminue de la distance parcourue par le décor
        self.distance_until_next = self.distance_until_next - world.speed * dt

        # Le temps avant le prochain bonus diminue
        self.time_until_powerup = self.time_until_powerup - dt

        # Compteur des pièces : quand il arrive à 0, on ajoute un groupe de pièces (ou un bonus)
        if self.distance_until_coins is not None:
            self.distance_until_coins = self.distance_until_coins - world.speed * dt
            if self.distance_until_coins <= 0:
                if self.time_until_powerup <= 0:
                    # Un bonus remplace le groupe de pièces : il est donc lui aussi entre deux obstacles
                    world.powerups.append(self.create_powerup())
                    self.time_until_powerup = self.rng.uniform(config.POWERUP_MIN_TIME, config.POWERUP_MAX_TIME)
                else:
                    world.coins.extend(self.create_coin_group())   # extend : ajoute toutes les pièces du groupe
                self.distance_until_coins = None

        # Compteur arrivé à 0 : nouvel obstacle + nouvel écart au hasard
        if self.distance_until_next <= 0:
            world.obstacles.append(self.create_obstacle(world.score))
            gap = self.rng.uniform(config.MIN_GAP, max_gap(world.score))
            self.distance_until_next = gap
            # Les pièces arrivent au milieu de l'écart, entre cet obstacle et le suivant
            self.distance_until_coins = gap / 2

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
            # Départ hors écran à droite pour laisser le temps à l'alerte clignotante de prévenir le joueur
            return Missile(config.WIDTH + config.MISSILE_WARNING_OFFSET, y)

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
            # Elle tombe du haut dans le tiers droit de l'écran pour laisser le temps de réagir
            x = self.rng.uniform(config.WIDTH * 0.68, config.WIDTH - config.BOMB_WIDTH)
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

    # Un bonus au hasard, juste à droite de l'écran
    def create_powerup(self):
        powerup_class = self.rng.choice(POWERUP_TYPES)
        y = self.rng.uniform(100, config.HEIGHT - 250)       # mêmes hauteurs que les pièces
        return powerup_class(config.WIDTH + 50, y)

    # Une ligne ou une vague de 8 pièces
    def create_coin_group(self):
        base_y = self.rng.uniform(100, config.HEIGHT - 250)
        wave = self.rng.random() < 0.5                       # une chance sur deux d'avoir une vague
        coins = []
        for i in range(8):
            y = base_y + math.sin(i * 0.6) * 40 if wave else base_y   # vague : la hauteur suit un sinus
            coins.append(Coin(config.WIDTH + 50 + i * 40, y))
        return coins
