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
        super().__init__(x, y, config.BIRD_WIDTH, config.BIRD_HEIGHT)
        # Variable interne pour oscillation
        self.time = 0
        self.base_y = y

    def hitbox(self):
        # Marge autour des ailes et des pattes pour coller au corps de l'oiseau
        return (self.x + 8, self.y + 6, self.width - 16, self.height - 12)

    def update(self, dt, scroll_speed):
        super().update(dt, scroll_speed)
        self.time += dt
        self.y = self.base_y + \
            math.sin(self.time * config.BIRD_PULSATION) * config.BIRD_AMPLITUDE


class Missile(Obstacle):
    def __init__(self, x, y):
        super().__init__(x, y, config.MISSILE_WIDTH, config.MISSILE_HEIGHT)

    def hitbox(self):
        # On exclut la flamme à l'arrière (droite) pour que seule la coque du missile touche
        return (self.x + 4, self.y + 5, self.width - 28, self.height - 10)

    def update(self, dt, scroll_speed):
        super().update(dt, scroll_speed+config.MISSILE_EXCESS_SPEED)


class Meteor(Obstacle):
    # Avance à gauche ET tombe : elle traverse l'écran en ligne droite, avec un angle
    # (en radians, 0 = horizontal). Le Spawner choisit l'angle pour qu'elle puisse toucher le joueur.
    def __init__(self, x, y, angle=math.radians(25)):
        super().__init__(x, y, config.METEOR_WIDTH, config.METEOR_HEIGHT)
        self.angle = angle

    def hitbox(self):
        # Hitbox centrée sur le rocher (sans la traînée de flamme en haut à droite)
        return (self.x + 6, self.y + 14, self.width - 24, self.height - 20)

    def update(self, dt, scroll_speed):
        # 1. Vers la gauche, un peu plus vite que le décor (et désactivée si elle sort à gauche)
        speed_x = scroll_speed + config.METEOR_EXCESS_SPEED
        super().update(dt, speed_x)

        # 2. Vers le bas : pour suivre la ligne droite, vitesse y = vitesse x × tan(angle)
        speed_y = speed_x * math.tan(self.angle)
        self.y = self.y + speed_y * dt

        # 3. Passée sous l'écran : on la désactive
        if self.y > config.HEIGHT:
            self.active = False


class AtomicBomb(Obstacle):
    # Tombe tout droit depuis le haut, de plus en plus vite (comme une chute libre).
    # « Tout droit » par rapport au décor : elle défile avec lui, sinon elle ne pourrait
    # jamais atteindre le joueur, qui reste toujours au même x à l'écran.
    def __init__(self, x, y=None):
        # Par défaut, la bombe part juste au-dessus de l'écran (pas encore visible)
        if y is None:
            y = -config.BOMB_HEIGHT
        super().__init__(x, y, config.BOMB_WIDTH, config.BOMB_HEIGHT)
        self.vy = 0  # vitesse verticale en pixels/seconde

    def hitbox(self):
        # Marge légère autour des ailerons et de la pointe
        return (self.x + 8, self.y + 10, self.width - 16, self.height - 18)

    def update(self, dt, scroll_speed):
        # 1. Défile vers la gauche avec le décor (et désactivée si elle sort à gauche)
        super().update(dt, scroll_speed)

        # 2. L'accélération change la vitesse...
        self.vy = self.vy + config.BOMB_GRAVITY * dt
        # 3. ... et la vitesse change la position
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
    # Avance en haut de l'écran et tire de temps en temps 2 rayons verticaux :
    # un qui part du drone, un qui part de sa base au sol, avec un passage entre les deux à gap_y.
    def __init__(self, x, y=0, gap_y=None):
        super().__init__(x, y, config.DRONE_WIDTH, config.DRONE_HEIGHT)
        self.timer = 0
        # gap_y = haut du passage. Par défaut : au milieu de la zone de jeu
        if gap_y is None:
            ground_top = config.HEIGHT - config.GROUND_HEIGHT
            gap_y = (ground_top - config.DRONE_GAP_HEIGHT) / 2
        self.gap_y = gap_y

    def update(self, dt, scroll_speed):
        # Plus lent que le décor, pour rester assez longtemps à l'écran et tirer
        super().update(dt, scroll_speed * config.DRONE_SPEED_RATIO)
        self.timer += dt

    def is_firing(self):
        # Mode « toujours actif » : les rayons tuent en permanence
        if config.DRONE_ALWAYS_FIRING:
            return True
        # Sinon : tire 1 sec toutes les 3 secondes (pendant la dernière seconde de chaque cycle)
        time_in_cycle = self.timer % config.DRONE_FIRE_PERIOD
        return time_in_cycle >= config.DRONE_FIRE_PERIOD - config.DRONE_FIRE_DURATION

    # Quand il ne tire pas, il vise : le contour des rayons reste affiché, le passage est toujours visible
    def is_aiming(self):
        return not self.is_firing()

    def base_rect(self):
        # Émetteur posé sur le sol, sous le drone (il avance avec lui), toujours présent
        base_x = self.x + (self.width - config.DRONE_BASE_WIDTH) / 2
        ground_top = config.HEIGHT - config.GROUND_HEIGHT
        base_y = ground_top - config.DRONE_BASE_HEIGHT
        return (base_x, base_y, config.DRONE_BASE_WIDTH, config.DRONE_BASE_HEIGHT)

    def beam_rects(self):
        # Les 2 rayons (x, y, largeur, hauteur), centrés sous le drone
        beam_x = self.x + (self.width - config.DRONE_BEAM_WIDTH) / 2
        drone_bottom = self.y + self.height
        gap_bottom = self.gap_y + config.DRONE_GAP_HEIGHT
        base_top = self.base_rect()[1]

        top_beam = (beam_x, drone_bottom, config.DRONE_BEAM_WIDTH, self.gap_y - drone_bottom)
        bottom_beam = (beam_x, gap_bottom, config.DRONE_BEAM_WIDTH, base_top - gap_bottom)
        return [top_beam, bottom_beam]

    def hitboxes(self):
        # Toujours : le drone et sa base. Pendant le tir : + les 2 rayons
        always = [self.hitbox(), self.base_rect()]
        if not self.is_firing():
            return always
        return always + self.beam_rects()
