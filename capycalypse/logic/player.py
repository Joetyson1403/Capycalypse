from capycalypse import config
from capycalypse.logic.entity import Entity


class Player(Entity):
    def __init__(self):
        super().__init__(
            x=config.PLAYER_X,
            y=config.HEIGHT / 2,
            width=config.PLAYER_WIDTH,
            height=config.PLAYER_HEIGHT,
        )
        self.vy = 0  # vitesse verticale en pixels/seconde
        self.thrusting = False  # True quand le joueur appuie

    def hitbox(self):
        """Hitbox légèrement réduite par rapport au sprite pour des collisions plus justes."""
        pad_x = 10
        pad_y = 8
        return (self.x + pad_x, self.y + pad_y, self.width - 2 * pad_x, self.height - 2 * pad_y)

    def update(self, dt, scroll_speed=0):
        # 1. L'accélération : la gravité tire vers le bas, la poussée vers le haut.
        acceleration = config.GRAVITY
        if self.thrusting:
            acceleration -= config.THRUST

        # 2. La vitesse change selon l'accélération.
        self.vy += acceleration * dt
        self.vy = max(
            -config.MAX_FALL_SPEED,
            min(self.vy, config.MAX_FALL_SPEED),
        )

        # 3. La position change selon la vitesse.
        self.y += self.vy * dt
        self.keep_on_screen()

    def keep_on_screen(self):
        # 1. Le plafond : on ne peut pas sortir par le haut.
        if self.y < 0:
            self.y = 0
            self.vy = 0

        # 2. Le sol : le bas autorisé = hauteur écran - sol - taille du joueur.
        lowest = config.HEIGHT - config.GROUND_HEIGHT - self.height
        if self.y > lowest:
            self.y = lowest
            self.vy = 0
