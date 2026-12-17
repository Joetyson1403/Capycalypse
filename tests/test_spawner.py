# Tests du Spawner (T17).
# Chaque test suit 3 étapes : préparer, agir, vérifier.
# On passe random.Random(42) au Spawner : le hasard est toujours le même, donc les tests aussi.

import random

from capycalypse import config
from capycalypse.logic.obstacles import AtomicBomb, Bird, Laser, LaserDrone, Meteor, Missile
from capycalypse.logic.powerups import DoubleCoins, Magnet, Shield
from capycalypse.logic.spawner import Spawner

DT = 1 / 60  # une image à 60 FPS
ALL_UNLOCKED = 10000  # score assez grand pour que tous les obstacles soient débloqués (T29)


class FakeWorld:
    # Faux World avec seulement ce dont le Spawner a besoin.
    # À remplacer par le vrai World quand T13 sera dans develop.
    def __init__(self):
        self.speed = config.START_SPEED
        self.obstacles = []
        self.coins = []  # le Spawner y ajoute les groupes de pièces (T22)
        self.powerups = []  # le Spawner y ajoute les bonus (T32)
        self.score = 0  # le Spawner l'utilise pour la difficulté (T29)


def test_pas_d_obstacle_tout_de_suite():
    # Préparer
    spawner = Spawner(random.Random(42))
    world = FakeWorld()

    # Agir : une seule image
    spawner.update(DT, world)

    # Vérifier : le joueur a le temps avant le premier obstacle
    assert world.obstacles == []


def test_un_obstacle_apparait_apres_l_ecart():
    # Préparer
    spawner = Spawner(random.Random(42))
    world = FakeWorld()

    # Agir : assez de temps pour dépasser MAX_GAP à la vitesse de départ
    frames = int((config.MAX_GAP / config.START_SPEED + 0.5) * 60)
    for _ in range(frames):
        spawner.update(DT, world)

    # Vérifier
    assert len(world.obstacles) >= 1


def test_l_ecart_reste_dans_les_limites():
    # Préparer
    spawner = Spawner(random.Random(42))
    world = FakeWorld()

    # Agir + vérifier à chaque image
    for _ in range(1000):
        spawner.update(DT, world)
        assert spawner.distance_until_next <= config.MAX_GAP


def test_l_ecart_entre_deux_obstacles_est_assez_grand():
    # Préparer
    spawner = Spawner(random.Random(42))
    world = FakeWorld()
    distance = 0
    spawn_distances = []  # distance parcourue au moment de chaque apparition

    # Agir : 1 minute de jeu
    for _ in range(60 * 60):
        count_before = len(world.obstacles)
        spawner.update(DT, world)
        distance += world.speed * DT
        if len(world.obstacles) > count_before:
            spawn_distances.append(distance)

    # Vérifier : entre deux obstacles, au moins MIN_GAP et au plus MAX_GAP (+ une image)
    for i in range(1, len(spawn_distances)):
        gap = spawn_distances[i] - spawn_distances[i - 1]
        assert gap >= config.MIN_GAP
        assert gap <= config.MAX_GAP + world.speed * DT


def test_les_obstacles_arrivent_sans_fin():
    # Préparer
    spawner = Spawner(random.Random(42))
    world = FakeWorld()

    # Agir : 5 minutes de jeu
    for _ in range(60 * 60 * 5):
        spawner.update(DT, world)

    # Vérifier : 5 min à START_SPEED, donc au moins distance / MAX_GAP obstacles
    distance_5min = config.START_SPEED * 60 * 5
    assert len(world.obstacles) >= int(distance_5min // config.MAX_GAP)


def test_un_obstacle_apparait_a_droite():
    # Préparer
    spawner = Spawner(random.Random(1))

    # Agir + vérifier sur 200 obstacles
    for _ in range(200):
        obstacle = spawner.create_obstacle(ALL_UNLOCKED)
        # Exceptions (T28) : le laser couvre tout l'écran, la bombe tombe du haut
        if isinstance(obstacle, (Laser, AtomicBomb)):
            continue
        # Les autres commencent hors de l'écran, à droite
        assert obstacle.x >= config.WIDTH


def test_les_obstacles_restent_dans_l_ecran():
    # Préparer
    spawner = Spawner(random.Random(42))
    ground_top = config.HEIGHT - config.GROUND_HEIGHT

    # Agir + vérifier sur 500 obstacles
    for _ in range(500):
        obstacle = spawner.create_obstacle(ALL_UNLOCKED)
        if isinstance(obstacle, Bird):
            # Avec l'ondulation, l'oiseau ne doit sortir ni en haut ni dans le sol
            assert obstacle.y - config.BIRD_AMPLITUDE >= 0
            assert obstacle.y + obstacle.height + config.BIRD_AMPLITUDE <= ground_top
        elif isinstance(obstacle, AtomicBomb):
            # La bombe part juste au-dessus de l'écran, mais dans sa largeur
            assert obstacle.y + obstacle.height <= 0
            assert 0 <= obstacle.x <= config.WIDTH - obstacle.width
        else:
            assert obstacle.y >= 0
            assert obstacle.y + obstacle.height <= ground_top


def test_il_y_a_des_oiseaux_et_des_missiles():
    # Préparer
    spawner = Spawner(random.Random(42))

    # Agir
    obstacles = [spawner.create_obstacle(ALL_UNLOCKED) for _ in range(50)]

    # Vérifier : les deux types apparaissent
    assert any(isinstance(o, Bird) for o in obstacles)
    assert any(isinstance(o, Missile) for o in obstacles)


def test_les_meteorites_traversent_la_colonne_du_joueur():
    # Préparer
    spawner = Spawner(random.Random(42))
    ground_top = config.HEIGHT - config.GROUND_HEIGHT
    meteors = []
    while len(meteors) < 30:
        obstacle = spawner.create_obstacle(ALL_UNLOCKED)
        if isinstance(obstacle, Meteor):
            meteors.append(obstacle)

    # Agir + vérifier : on fait voler chaque météorite jusqu'au x du joueur
    for meteor in meteors:
        while meteor.active and meteor.x > config.PLAYER_X:
            meteor.update(DT, config.START_SPEED)
        # Elle y arrive encore active, à une hauteur où le joueur peut être
        assert meteor.active == True
        assert 0 <= meteor.y <= ground_top


def test_le_passage_du_drone_est_dans_la_zone_de_jeu():
    # Préparer
    spawner = Spawner(random.Random(42))
    ground_top = config.HEIGHT - config.GROUND_HEIGHT

    # Agir + vérifier sur 500 obstacles
    for _ in range(500):
        obstacle = spawner.create_obstacle(ALL_UNLOCKED)
        if isinstance(obstacle, LaserDrone):
            assert obstacle.gap_y > obstacle.y + obstacle.height
            assert obstacle.gap_y + config.DRONE_GAP_HEIGHT <= ground_top - config.DRONE_BASE_HEIGHT


def test_les_6_sortes_d_obstacles_apparaissent():
    # Préparer
    spawner = Spawner(random.Random(42))

    # Agir
    obstacles = [spawner.create_obstacle(ALL_UNLOCKED) for _ in range(200)]

    # Vérifier : chaque sorte apparaît au moins une fois (T28)
    for obstacle_class in [Bird, Missile, Meteor, AtomicBomb, Laser, LaserDrone]:
        assert any(type(o) == obstacle_class for o in obstacles)


def test_les_bonus_apparaissent_regulierement():
    # Préparer
    spawner = Spawner(random.Random(42))
    world = FakeWorld()

    # Agir : 2 minutes de jeu
    for _ in range(60 * 120):
        spawner.update(DT, world)

    # Vérifier : un bonus toutes les 8 à 15 secondes (+ l'attente d'une place entre deux obstacles)
    assert 6 <= len(world.powerups) <= 15


def test_les_3_bonus_apparaissent():
    # Préparer
    spawner = Spawner(random.Random(42))

    # Agir
    powerups = [spawner.create_powerup() for _ in range(50)]

    # Vérifier : les 3 sortes sont là, et chaque bonus commence à droite de l'écran
    assert {type(p) for p in powerups} == {Shield, DoubleCoins, Magnet}
    assert all(p.x >= config.WIDTH for p in powerups)


def test_meme_graine_meme_hasard():
    # Préparer : deux spawners avec la même graine
    spawner_a = Spawner(random.Random(42))
    spawner_b = Spawner(random.Random(42))

    # Agir
    a = [spawner_a.create_obstacle(ALL_UNLOCKED) for _ in range(10)]
    b = [spawner_b.create_obstacle(ALL_UNLOCKED) for _ in range(10)]

    # Vérifier : exactement les mêmes obstacles
    assert [(type(o), o.y) for o in a] == [(type(o), o.y) for o in b]
