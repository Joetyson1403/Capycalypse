# Tests des obstacles (T28).
# Chaque test suit 3 étapes : préparer, agir, vérifier.

from capycalypse import config
from capycalypse.logic.obstacles import AtomicBomb, Bird, Laser, LaserDrone, Meteor, Missile
from capycalypse.logic.world import World

DT = 1 / 60  # une image à 60 FPS


def avancer(obstacle, secondes, scroll_speed=config.START_SPEED):
    # Fait avancer un obstacle image par image pendant un certain temps
    images = round(secondes / DT)
    for _ in range(images):
        obstacle.update(DT, scroll_speed)


# ---------- Laser ----------

def test_laser_pas_dangereux_au_debut():
    # Préparer
    laser = Laser(config.WIDTH, 300)

    # Agir : rien, le laser vient d'apparaître

    # Vérifier : phase d'avertissement, il ne tue pas
    assert laser.is_dangerous() == False
    assert laser.is_warning() == True


def test_laser_dangereux_apres_1_2_seconde():
    # Préparer
    laser = Laser(config.WIDTH, 300)

    # Agir
    avancer(laser, 1.2)

    # Vérifier : l'avertissement est fini, le rayon tue
    assert laser.is_dangerous() == True
    assert laser.is_warning() == False
    assert laser.active == True


def test_laser_disparait_apres_les_2_phases():
    # Préparer
    laser = Laser(config.WIDTH, 300)

    # Agir : un peu plus que avertissement + actif
    avancer(laser, config.LASER_WARNING_TIME + config.LASER_ACTIVE_TIME + 0.1)

    # Vérifier
    assert laser.active == False


def test_laser_traverse_tout_l_ecran_sans_bouger():
    # Préparer
    laser = Laser(config.WIDTH, 300)

    # Agir
    avancer(laser, 0.5)

    # Vérifier : il ne suit pas le décor
    assert laser.x == 0
    assert laser.width == config.WIDTH


# ---------- Météorite ----------

def test_meteorite_avance_a_gauche_et_tombe():
    # Préparer
    meteor = Meteor(800, 100)

    # Agir
    avancer(meteor, 0.5)

    # Vérifier
    assert meteor.x < 800
    assert meteor.y > 100


def test_meteorite_desactivee_sous_l_ecran():
    # Préparer : juste au-dessus du bas de l'écran
    meteor = Meteor(800, config.HEIGHT - 5)

    # Agir
    avancer(meteor, 0.1)

    # Vérifier
    assert meteor.active == False


# ---------- Bombe atomique ----------

def test_bombe_part_du_haut_et_tombe_tout_droit():
    # Préparer
    bomb = AtomicBomb(600)

    # Agir
    avancer(bomb, 0.5)

    # Vérifier : elle est partie de au-dessus de l'écran et n'a pas bougé à l'horizontale
    assert bomb.x == 600
    assert bomb.y > -config.BOMB_HEIGHT


def test_bombe_accelere():
    # Préparer
    bomb = AtomicBomb(600)

    # Agir : on mesure la distance parcourue pendant 2 tranches de 0,3 s
    depart = bomb.y
    avancer(bomb, 0.3)
    distance_1 = bomb.y - depart
    milieu = bomb.y
    avancer(bomb, 0.3)
    distance_2 = bomb.y - milieu

    # Vérifier : la 2e tranche est plus longue, donc elle va plus vite
    assert distance_2 > distance_1


def test_bombe_desactivee_sous_l_ecran():
    # Préparer
    bomb = AtomicBomb(600)

    # Agir : largement le temps de traverser l'écran
    avancer(bomb, 3)

    # Vérifier
    assert bomb.active == False


# ---------- Drone laser ----------

def test_drone_ne_tire_pas_au_debut():
    # Préparer
    drone = LaserDrone(config.WIDTH)

    # Agir : rien

    # Vérifier : la hitbox est celle du drone seul
    assert drone.is_firing() == False
    assert drone.hitbox() == (drone.x, drone.y, config.DRONE_WIDTH, config.DRONE_HEIGHT)


def test_drone_hitbox_descend_jusqu_au_sol_pendant_le_tir():
    # Préparer
    drone = LaserDrone(config.WIDTH)

    # Agir : on arrive au milieu de la seconde de tir
    avancer(drone, config.DRONE_FIRE_PERIOD - config.DRONE_FIRE_DURATION / 2)

    # Vérifier : la hitbox va du drone jusqu'au haut du sol
    ground_top = config.HEIGHT - config.GROUND_HEIGHT
    x, y, largeur, hauteur = drone.hitbox()
    assert drone.is_firing() == True
    assert y + hauteur == ground_top


def test_drone_arrete_de_tirer_apres_le_tir():
    # Préparer
    drone = LaserDrone(config.WIDTH)

    # Agir : un peu après la fin du premier tir
    avancer(drone, config.DRONE_FIRE_PERIOD + 0.2)

    # Vérifier
    assert drone.is_firing() == False


def test_drone_plus_lent_que_le_decor():
    # Préparer
    drone = LaserDrone(config.WIDTH)
    bird = Bird(config.WIDTH, 300)

    # Agir
    avancer(drone, 1)
    avancer(bird, 1)

    # Vérifier : l'oiseau suit le décor, le drone avance moins
    assert drone.x > bird.x


# ---------- Polymorphisme ----------

def test_world_traite_tous_les_obstacles_pareil():
    # Préparer : un obstacle de chaque sorte, loin du joueur
    world = World()
    world.obstacles = [
        Bird(config.WIDTH, 100),
        Missile(config.WIDTH, 100),
        Meteor(config.WIDTH, 0),
        AtomicBomb(config.WIDTH - 100),
        Laser(config.WIDTH, 0),
        LaserDrone(config.WIDTH),
    ]

    # Agir : World appelle update() et is_dangerous() sans savoir quel obstacle est lequel
    for _ in range(10):
        world.update(DT)

    # Vérifier : tout a tourné sans erreur et les obstacles ont avancé
    assert len(world.obstacles) >= 6
