from capycalypse.logic.entity import Entity
from capycalypse import config
import math


class Obstacle(Entity):
    def update(self, dt, scroll_speed):
        # Avancement
        self.x = self.x - dt * scroll_speed

        # Détection dehors écran
        if self.x + self.width < 0:
            self.active = False

    def is_dangerous(self):
        # Par défaut, toucher un obstacle fait perdre. Le Laser réécrit cette méthode.
        return True


class Bird(Obstacle):
    def __init__(self, x, y):
        # Tailles oiseaux risquent de changer en fonction des assets
        super().__init__(x, y, config.BIRD_WIDTH, config.BIRD_HEIGHT)
        # Variable interne pour oscillation
        self.time = 0
        self.base_y = y

    def update(self, dt, scroll_speed):
        super().update(dt, scroll_speed)
        self.time += dt
        self.y = self.base_y + \
            math.sin(self.time * config.BIRD_PULSATION) * config.BIRD_AMPLITUDE


class Missile(Obstacle):
    def __init__(self, x, y):
        super().__init__(x, y, config.MISSILE_WIDTH, config.MISSILE_HEIGHT)

    def update(self, dt, scroll_speed):
        super().update(dt, scroll_speed+config.MISSILE_EXCESS_SPEED)


class Meteor(Obstacle):
    # Avance à gauche avec le décor ET tombe : elle traverse l'écran en diagonale
    def __init__(self, x, y):
        super().__init__(x, y, config.METEOR_WIDTH, config.METEOR_HEIGHT)

    def update(self, dt, scroll_speed):
        # 1. Vers la gauche, comme tous les obstacles (et désactivée si elle sort à gauche)
        super().update(dt, scroll_speed)

        # 2. Vers le bas, à vitesse constante
        self.y = self.y + config.METEOR_FALL_SPEED * dt

        # 3. Passée sous l'écran : on la désactive
        if self.y > config.HEIGHT:
            self.active = False


class AtomicBomb(Obstacle):
    # Tombe tout droit depuis le haut, de plus en plus vite (comme une chute libre)
    def __init__(self, x, y=None):
        # Par défaut, la bombe part juste au-dessus de l'écran (pas encore visible)
        if y is None:
            y = -config.BOMB_HEIGHT
        super().__init__(x, y, config.BOMB_WIDTH, config.BOMB_HEIGHT)
        self.vy = 0  # vitesse verticale en pixels/seconde

    def update(self, dt, scroll_speed):
        # Pas de super().update() : la bombe ne suit pas le décor, elle tombe tout droit.
        # 1. L'accélération change la vitesse...
        self.vy = self.vy + config.BOMB_GRAVITY * dt
        # 2. ... et la vitesse change la position
        self.y = self.y + self.vy * dt

        # Passée sous l'écran : on la désactive
        if self.y > config.HEIGHT:
            self.active = False


class Laser(Obstacle):
    # Rayon horizontal sur toute la largeur de l'écran, en 3 phases :
    # avertissement (clignote, ne tue pas) → actif (tue) → disparaît
    def __init__(self, x, y):
        # x est ignoré : le rayon traverse toujours tout l'écran
        super().__init__(0, y, config.WIDTH, config.LASER_HEIGHT)
        self.timer = 0

    def update(self, dt, scroll_speed):
        # Pas de super().update() : le laser reste en place, il ne suit pas le décor
        self.timer += dt
        if self.timer > config.LASER_WARNING_TIME + config.LASER_ACTIVE_TIME:
            self.active = False

    def is_warning(self):
        # Phase d'avertissement : l'affichage peut faire clignoter le rayon
        return self.timer < config.LASER_WARNING_TIME

    def is_dangerous(self):
        return self.timer >= config.LASER_WARNING_TIME


class LaserDrone(Obstacle):
    # Avance en haut de l'écran et tire de temps en temps un rayon vertical jusqu'au sol
    def __init__(self, x, y=0):
        super().__init__(x, y, config.DRONE_WIDTH, config.DRONE_HEIGHT)
        self.timer = 0

    def update(self, dt, scroll_speed):
        # Plus lent que le décor, pour rester assez longtemps à l'écran et tirer
        super().update(dt, scroll_speed * config.DRONE_SPEED_RATIO)
        self.timer += dt

    # Tire 1 sec toutes les 3 secondes (pendant la dernière seconde de chaque cycle)
    def is_firing(self):
        time_in_cycle = self.timer % config.DRONE_FIRE_PERIOD
        return time_in_cycle >= config.DRONE_FIRE_PERIOD - config.DRONE_FIRE_DURATION

    def hitbox(self):
        # Sans tir : seulement le drone
        if not self.is_firing():
            return super().hitbox()

        # Pendant le tir : la hitbox descend du drone jusqu'au sol
        ground_top = config.HEIGHT - config.GROUND_HEIGHT
        return (self.x, self.y, self.width, ground_top - self.y)
