# Tests de la difficulté progressive (T29).
# Chaque test suit 3 étapes : préparer, agir, vérifier.

import random

import pytest

from capycalypse import config
from capycalypse.logic.obstacles import Bird, LaserDrone, Missile
from capycalypse.logic.spawner import UNLOCKS, Spawner, available_obstacles, max_gap
from capycalypse.logic.world import World, speed_at

DT = 1 / 60  # une image à 60 FPS


# --- Vitesse ---

def test_vitesse_au_depart():
    assert speed_at(0) == config.START_SPEED
    assert World().speed == config.START_SPEED


def test_vitesse_apres_10_secondes():
    assert speed_at(10) == config.START_SPEED + config.ACCELERATION * 10


def test_vitesse_plafonnee_apres_1000_secondes():
    assert speed_at(1000) == config.MAX_SPEED


def test_le_monde_accelere_pendant_la_partie():
    # Préparer
    world = World()

    # Agir : 1 seconde de jeu (le premier obstacle n'a pas le temps d'arriver)
    for _ in range(60):
        world.update(DT)

    # Vérifier
    assert world.speed == pytest.approx(config.START_SPEED + config.ACCELERATION)


# --- Score ---

def test_le_score_est_la_distance_en_metres():
    world = World()
    assert world.score == 0
    world.distance_px = 10 * config.PIXELS_PER_METER + 1
    assert world.score == 10


# --- Déblocage des obstacles ---

def test_seulement_des_oiseaux_au_depart():
    assert available_obstacles(0) == [Bird]


def test_chaque_obstacle_se_debloque_a_son_palier():
    for meters, obstacle_class in UNLOCKS:
        assert obstacle_class in available_obstacles(meters)
        assert obstacle_class not in available_obstacles(meters - 1)


def test_le_spawner_respecte_les_paliers():
    # Préparer
    spawner = Spawner(random.Random(42))

    # Agir + vérifier : que des oiseaux au départ, puis tout à la fin
    assert {type(spawner.create_obstacle(0)) for _ in range(100)} == {Bird}
    last_unlock = UNLOCKS[-1][0]
    types = {type(spawner.create_obstacle(last_unlock)) for _ in range(300)}
    assert types == {obstacle_class for _, obstacle_class in UNLOCKS}


def test_update_utilise_le_score_du_monde():
    # Préparer : un monde déjà loin, avec un obstacle prêt à apparaître
    world = World()
    world.distance_px = 100000 * config.PIXELS_PER_METER
    world.spawner = Spawner(random.Random(42))

    # Agir : 200 apparitions forcées
    for _ in range(200):
        world.spawner.distance_until_next = 0
        world.spawner.update(DT, world)
        # L'écart maximal est arrivé à son minimum
        assert world.spawner.distance_until_next == config.MIN_GAP

    # Vérifier : les obstacles difficiles sont bien là
    types = {type(o) for o in world.obstacles}
    assert Missile in types
    assert LaserDrone in types


# --- Écart entre obstacles ---

def test_l_ecart_maximal_diminue_avec_le_score():
    assert max_gap(0) == config.MAX_GAP
    assert max_gap(500) < max_gap(100) < max_gap(0)


def test_l_ecart_maximal_ne_descend_pas_sous_min_gap():
    assert max_gap(1000000) == config.MIN_GAP


def test_le_missile_apparait_avec_marge_d_alerte():
    # Vérifie que les missiles apparaissent hors écran pour laisser l'alerte clignoter avant l'impact
    spawner = Spawner(random.Random(42))
    missiles = [o for o in (spawner.create_obstacle(10000) for _ in range(200)) if isinstance(o, Missile)]
    assert len(missiles) > 0
    assert all(m.x == config.WIDTH + config.MISSILE_WARNING_OFFSET for m in missiles)
