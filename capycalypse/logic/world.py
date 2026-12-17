import math

from capycalypse import config
from capycalypse.logic.player import Player
from capycalypse.logic.spawner import Spawner

MAGNET_RADIUS = 250                           # l'aimant attire les pièces à moins de 250 px (T32)
MAGNET_SPEED = 900                            # vitesse des pièces attirées, en pixels/seconde


def speed_at(time):
    # Vitesse du décor après « time » secondes : elle augmente, mais ne dépasse jamais MAX_SPEED
    return min(config.START_SPEED + config.ACCELERATION * time, config.MAX_SPEED)


class World:
    # Tout ce qui existe pendant une partie

    def __init__(self):
        self.player = Player()
        self.spawner = Spawner()
        self.obstacles = []                   # remplis plus tard par le Spawner (T17)
        self.coins = []                       # les pièces présentes à l'écran (T22)
        self.coins_collected = 0              # nombre de pièces ramassées pendant la partie (T23)
        self.powerups = []                    # les objets à effet présents à l'écran (T31)
        self.effects = {}                     # effets actifs : nom de l'effet -> secondes restantes (T31)
        self.speed = config.START_SPEED       # vitesse du défilement, en pixels/seconde
        self.distance_px = 0                  # distance parcourue depuis le début
        self.time = 0                         # temps écoulé depuis le début, en secondes
        self.game_over = False                # True quand le joueur a perdu (T18)
        self.events = []                      # messages pour l'interface : "coin", "hit"...

    def update(self, dt):
        if self.game_over:                    # partie perdue : plus rien ne bouge
            return

        self.time += dt
        self.distance_px += self.speed * dt   # distance = vitesse × temps
        
        # Ajout d'un obstacle (Spawner gère lui même les timing + la liste)
        self.spawner.update(dt, self)

        self.player.update(dt)
        for obstacle in self.obstacles:
            obstacle.update(dt, self.speed)

        # Le jeu accélère : nouvelle vitesse pour la prochaine image (T29)
        self.speed = speed_at(self.time)

        # On garde seulement les obstacles encore actifs (pas sortis de l'écran)
        self.obstacles = [o for o in self.obstacles if o.active]   # Fabreique une nouvelle liste avec chaque obstable o de la liste, seulement si o.active est vrai

        # Aimant (T32) : les pièces proches avancent vers le joueur
        if "magnet" in self.effects:
            for coin in self.coins:
                dx = self.player.x - coin.x
                dy = self.player.y - coin.y
                distance = math.hypot(dx, dy)             # Pythagore : racine(dx² + dy²)
                if 0 < distance < MAGNET_RADIUS:
                    # dx / distance et dy / distance : la direction, avec une longueur de 1
                    coin.x += dx / distance * MAGNET_SPEED * dt
                    coin.y += dy / distance * MAGNET_SPEED * dt

        # Pièces (T23) : elles avancent, puis on regarde si le joueur les touche
        for coin in self.coins:
            coin.update(dt, self.speed)
            if coin.active and self.player.collides(coin):
                coin.active = False                       # ramassée : elle disparaît
                value = coin.value
                if "double" in self.effects:              # pièces x2 (T32)
                    value = value * 2
                self.coins_collected += value             # le compteur augmente
                self.events.append("coin")                # pour jouer un son plus tard (T36)

        # On garde seulement les pièces actives (ni ramassées, ni sorties de l'écran)
        self.coins = [c for c in self.coins if c.active]

        # Effets (T31) : le temps restant diminue, et on supprime ceux qui sont finis
        for name in list(self.effects):                   # list() : on peut supprimer pendant la boucle
            self.effects[name] -= dt
            if self.effects[name] <= 0:
                del self.effects[name]

        # Objets à effet (T31) : ramassés comme les pièces, puis on applique leur effet
        for powerup in self.powerups:
            powerup.update(dt, self.speed)
            if powerup.active and self.player.collides(powerup):
                powerup.active = False
                powerup.apply(self)
                self.events.append("powerup")             # pour jouer un son plus tard (T36)
        self.powerups = [p for p in self.powerups if p.active]

        # Verif collisions
        for obstacle in self.obstacles:
            if obstacle.is_dangerous() and self.player.collides(obstacle):
                if "shield" in self.effects:              # bouclier actif : il absorbe le choc (T31)
                    del self.effects["shield"]
                    obstacle.active = False               # l'obstacle est détruit
                    self.events.append("shield_break")    # permet à l'interface d'afficher un flash / feedback
                else:
                    self.game_over = True
                    self.events.append("hit")                 # pour jouer un son (T36)

    # Paliers des décors : (distance en mètres, nom du monde) (T34)
    STAGES = [
        (0, "earth"),       # Terre apocalyptique au départ
        (1000, "sky"),      # Ciel à partir de 1000 m
        (2500, "space"),    # Univers à partir de 2500 m
    ]

    # Le score en mètres : grâce à @property, on écrit world.score (sans parenthèses)
    # comme si c'était une variable, mais c'est calculé à partir de distance_px
    @property
    def score(self):
        return int(self.distance_px / config.PIXELS_PER_METER)

    # Le monde actuel selon la distance parcourue (T34) : "earth", "sky" ou "space"
    @property
    def stage(self):
        current = self.STAGES[0][1]              # Par défaut : le premier monde ("earth")
        for meters, name in self.STAGES:         # On parcourt chaque palier dans l'ordre
            if self.score >= meters:             # Si le joueur a atteint ce palier...
                current = name                   # ... on passe dans ce monde
        return current