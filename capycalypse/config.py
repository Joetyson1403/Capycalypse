# Taille de l'écran
WIDTH = 1280
HEIGHT = 720

# Réglages de jeu
FPS = 60
GROUND_HEIGHT = 60  # hauteur du sol en bas de l'écran

# Joueur (il reste toujours à ce x, c'est le décor qui défile)
PLAYER_X = 200
PLAYER_WIDTH = 84
PLAYER_HEIGHT = 64

# Physique du joueur (pixels par seconde, ou par seconde²)
GRAVITY = 1800  # tire vers le bas
THRUST = 3200  # pousse vers le haut quand on appuie
MAX_FALL_SPEED = 900

# Pièces
COIN_SIZE = 38
COIN_SPACING = 48

# Défilement et difficulté
START_SPEED = 400  # vitesse du décor au départ
MAX_SPEED = 1100
ACCELERATION = 8  # pixels/s gagnés chaque seconde
PIXELS_PER_METER = 50

# Génération des obstacles (en pixels de distance)
MIN_GAP = 350
MAX_GAP = 700
GAP_SHRINK = 0.35  # pixels retirés à l'écart maximal pour chaque mètre parcouru (T29)

# Apparition des bonus : bouclier, pièces x2, aimant (en secondes entre deux bonus)
POWERUP_MIN_TIME = 8
POWERUP_MAX_TIME = 15

# Paramètres obstacle oiseau
BIRD_WIDTH = 68
BIRD_HEIGHT = 46

# Paramètres oscillation oiseau
BIRD_PULSATION = 4
BIRD_AMPLITUDE = 60

# Paramètres obstacle missile
MISSILE_WIDTH = 110
MISSILE_HEIGHT = 36

# Paramètres obstacle laser
LASER_HEIGHT = 24
LASER_WARNING_TIME = 1
LASER_ACTIVE_TIME = 1

# Paramètres obstacle météorite (avance à gauche et tombe en diagonale, angle au hasard)
METEOR_WIDTH = 62
METEOR_HEIGHT = 62
METEOR_EXCESS_SPEED = 150  # pixels/s en + du décor vers la gauche

# Paramètres obstacle bombe atomique (tombe tout droit en accélérant)
BOMB_WIDTH = 56
BOMB_HEIGHT = 86
BOMB_GRAVITY = 220  # pixels/s² : chute douce, lisible et esquivable

# Paramètres drone laser (en haut de l'écran, tire un rayon vertical)
DRONE_WIDTH = 86
DRONE_HEIGHT = 44
DRONE_SPEED_RATIO = 0.85  # plus lent que le décor, mais évite que les obstacles suivants le rattrapent
DRONE_ALWAYS_FIRING = True  # True : rayons toujours actifs ; False : tirs réguliers (réglages ci-dessous)
DRONE_FIRE_PERIOD = 3  # un tir toutes les 3 secondes...
DRONE_FIRE_DURATION = 1  # ... qui dure 1 seconde (entre deux tirs, le contour des rayons reste affiché)
DRONE_BEAM_WIDTH = 16  # largeur des rayons
DRONE_GAP_HEIGHT = 240  # hauteur du passage entre les 2 rayons (confortable pour le capybara)
DRONE_BASE_WIDTH = DRONE_WIDTH  # base au sol, d'où part le rayon du bas : même taille que le drone
DRONE_BASE_HEIGHT = DRONE_HEIGHT

# Vitesse en + du missile (Pour aller + vite que le décor)
MISSILE_EXCESS_SPEED = 500
MISSILE_WARNING_OFFSET = 650  # distance hors écran à droite pendant l'alerte façon Jetpack Joyride

# Scène d'introduction (défilement du lore)
SCROLL_SPEED = 50
LINE_SPACING = 68
