# tests/test_trail.py : vérifie la traînée arc-en-ciel (T35)
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame

from capycalypse.logic.player import Player
from capycalypse.ui.trail import COLORS, RainbowTrail


def test_la_trainee_a_6_couleurs():
    assert len(COLORS) == 6


def test_la_trainee_ajoute_et_decale_les_points():
    player = Player()
    trail = RainbowTrail(length=5)

    trail.update(0.1, player, 400)
    assert len(trail.points) == 1
    first_x = trail.points[0][0]

    trail.update(0.1, player, 400)
    assert len(trail.points) == 2
    # Le premier point a reculé de 400 * 0.1 = 40 pixels vers la gauche
    assert trail.points[0][0] == first_x - 40


def test_la_trainee_respecte_sa_longueur_max():
    player = Player()
    trail = RainbowTrail(length=10)

    for _ in range(25):
        trail.update(0.016, player, 400)

    assert len(trail.points) == 10


def test_draw_trainee_sans_erreur():
    pygame.init()
    screen = pygame.Surface((1280, 720))
    player = Player()
    trail = RainbowTrail()

    for _ in range(5):
        trail.update(0.016, player, 400)

    trail.draw(screen)
