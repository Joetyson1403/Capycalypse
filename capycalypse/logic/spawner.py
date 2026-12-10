import math
import random

from capycalypse import config
from capycalypse.logic.coin import Coin
from capycalypse.logic.obstacles import Bird, Missile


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

    def update(self, dt, world):
        # TODO : Actuellement Spawner s'occupe lui meme de rajouter un objet et ne le retourne pas
        # Serait conseillé qu'il ne s'occupe que d'envoyer

        # Le compteur diminue de la distance parcourue par le décor
        self.distance_until_next = self.distance_until_next - world.speed * dt

        # Compteur des pièces : quand il arrive à 0, on ajoute un groupe de pièces
        if self.distance_until_coins is not None:
            self.distance_until_coins = self.distance_until_coins - world.speed * dt
            if self.distance_until_coins <= 0:
                world.coins.extend(self.create_coin_group())   # extend : ajoute toutes les pièces du groupe
                self.distance_until_coins = None

        # Compteur arrivé à 0 : nouvel obstacle + nouvel écart au hasard
        if self.distance_until_next <= 0:
            world.obstacles.append(self.create_obstacle())
            gap = self.rng.uniform(config.MIN_GAP, config.MAX_GAP)
            self.distance_until_next = gap
            # Les pièces arrivent au milieu de l'écart, entre cet obstacle et le suivant
            self.distance_until_coins = gap / 2

    def create_obstacle(self):
        # Choix du type d'obstacle au hasard
        obstacle_class = self.rng.choice([Bird, Missile])

        # Haut du sol (les obstacles ne doivent pas rentrer dedans)
        ground_top = config.HEIGHT - config.GROUND_HEIGHT

        # Hauteur au hasard, en restant dans l'écran
        if obstacle_class == Bird:
            # L'oiseau monte et descend de BIRD_AMPLITUDE : on garde cette marge en haut et en bas
            lowest = ground_top - config.BIRD_HEIGHT - config.BIRD_AMPLITUDE
            y = self.rng.uniform(config.BIRD_AMPLITUDE, lowest)
        else:
            lowest = ground_top - config.MISSILE_HEIGHT
            y = self.rng.uniform(0, lowest)

        # Création juste à droite de l'écran (pas encore visible)
        return obstacle_class(config.WIDTH, y)

    # Une ligne ou une vague de 8 pièces
    def create_coin_group(self):
        base_y = self.rng.uniform(100, config.HEIGHT - 250)
        wave = self.rng.random() < 0.5                       # une chance sur deux d'avoir une vague
        coins = []
        for i in range(8):
            y = base_y + math.sin(i * 0.6) * 40 if wave else base_y   # vague : la hauteur suit un sinus
            coins.append(Coin(config.WIDTH + 50 + i * 40, y))
        return coins
