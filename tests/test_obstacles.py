# Tests des obstacles (T28).
# Chaque test suit 3 étapes : préparer, agir, vérifier.

import math

from capycalypse import config
from capycalypse.logic.entity import Entity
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


def test_meteorite_suit_son_angle():
    # Préparer : deux météorites, une presque à plat, une très penchée
    a_plat = Meteor(800, 100, math.radians(10))
    penchee = Meteor(800, 100, math.radians(45))

    # Agir
    avancer(a_plat, 0.3)
    avancer(penchee, 0.3)

    # Vérifier : même avancée à gauche, mais la penchée est descendue plus bas
    assert a_plat.x == penchee.x
    assert penchee.y > a_plat.y


def test_meteorite_desactivee_sous_l_ecran():
    # Préparer : juste au-dessus du bas de l'écran
    meteor = Meteor(800, config.HEIGHT - 5)

    # Agir
    avancer(meteor, 0.1)

    # Vérifier
    assert meteor.active == False


# ---------- Bombe atomique ----------

def test_bombe_part_du_haut_et_tombe_tout_droit():
    # Préparer : une bombe et un oiseau au même x
    bomb = AtomicBomb(600)
    bird = Bird(600, 300)

    # Agir
    avancer(bomb, 0.5)
    avancer(bird, 0.5)

    # Vérifier : elle est partie d'au-dessus de l'écran, elle descend,
    # et à l'horizontale elle suit juste le décor, comme l'oiseau (aucune vitesse à elle)
    assert bomb.y > -config.BOMB_HEIGHT
    assert bomb.x == bird.x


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

def avancer_jusqu_au_tir(drone):
    # Milieu de la seconde de tir du premier cycle (en mode « toujours actif », il tire déjà)
    avancer(drone, config.DRONE_FIRE_PERIOD - config.DRONE_FIRE_DURATION / 2)


def test_drone_toujours_actif_par_defaut():
    # Préparer
    drone = LaserDrone(config.WIDTH)

    # Agir : rien, il vient d'apparaître

    # Vérifier : les rayons sont déjà là et tuent
    assert config.DRONE_ALWAYS_FIRING == True
    assert drone.is_firing() == True
    assert len(drone.hitboxes()) == 4


def test_drone_a_tirs_reguliers_ne_tire_pas_au_debut(monkeypatch):
    # Préparer : mode à tirs réguliers
    monkeypatch.setattr(config, "DRONE_ALWAYS_FIRING", False)
    drone = LaserDrone(config.WIDTH)

    # Agir : rien

    # Vérifier : il vise (contour affiché), seuls le drone et sa base peuvent toucher
    assert drone.is_firing() == False
    assert drone.is_aiming() == True
    assert drone.hitboxes() == [drone.hitbox(), drone.base_rect()]


def test_drone_a_tirs_reguliers_tire_puis_s_arrete(monkeypatch):
    # Préparer
    monkeypatch.setattr(config, "DRONE_ALWAYS_FIRING", False)
    drone = LaserDrone(config.WIDTH)

    # Agir + vérifier : il tire pendant la dernière seconde du cycle...
    avancer_jusqu_au_tir(drone)
    assert drone.is_firing() == True
    assert drone.is_aiming() == False

    # ... puis recommence à viser
    avancer(drone, config.DRONE_FIRE_DURATION / 2 + 0.2)
    assert drone.is_firing() == False
    assert drone.is_aiming() == True


def test_drone_tire_2_rayons_avec_un_passage():
    # Préparer
    drone = LaserDrone(config.WIDTH, 0, gap_y=300)

    # Agir
    avancer_jusqu_au_tir(drone)

    # Vérifier : drone + base + 2 rayons ; le haut va du drone au passage, le bas du passage à la base
    haut, bas = drone.beam_rects()
    assert drone.is_firing() == True
    assert len(drone.hitboxes()) == 4
    assert haut[1] == drone.y + drone.height
    assert haut[1] + haut[3] == 300
    assert bas[1] == 300 + config.DRONE_GAP_HEIGHT
    assert bas[1] + bas[3] == drone.base_rect()[1]


def test_drone_a_une_base_au_sol_qui_le_suit():
    # Préparer
    drone = LaserDrone(config.WIDTH)
    ground_top = config.HEIGHT - config.GROUND_HEIGHT

    # Agir
    avancer(drone, 1)

    # Vérifier : la base est posée sur le sol, centrée sous le drone
    base_x, base_y, base_largeur, base_hauteur = drone.base_rect()
    assert base_y + base_hauteur == ground_top
    assert base_x + base_largeur / 2 == drone.x + drone.width / 2


def test_on_passe_dans_le_trou_mais_pas_dans_le_rayon():
    # Préparer : passage de 300 à 450 px, deux « joueurs » sous le drone
    drone = LaserDrone(config.WIDTH, 0, gap_y=300)
    avancer_jusqu_au_tir(drone)
    centre_x = drone.x + drone.width / 2
    dans_le_trou = Entity(centre_x - 32, 350, 64, 48)
    dans_le_rayon = Entity(centre_x - 32, 150, 64, 48)

    # Agir + vérifier
    assert drone.collides(dans_le_trou) == False
    assert drone.collides(dans_le_rayon) == True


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
