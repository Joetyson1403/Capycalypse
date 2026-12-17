# tests/test_hud.py : vérifie l'affichage des bonus actifs (T32)
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame

from capycalypse import config
from capycalypse.ui.app import App
from capycalypse.ui.hud import EFFECT_ICONS, Hud


def count_drawn_pixels(effects):
    # Dessine les bonus sur une image vide, puis compte les pixels qui ont été dessinés
    surface = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
    Hud().draw_effects(surface, effects)
    return pygame.mask.from_surface(surface).count()


def test_rien_ne_s_affiche_sans_bonus():
    App()
    assert count_drawn_pixels({}) == 0


def test_chaque_bonus_actif_s_affiche():
    App()
    for name in EFFECT_ICONS:
        assert count_drawn_pixels({name: 5.0}) > 0


def test_plusieurs_bonus_s_affichent_en_meme_temps():
    App()
    one = count_drawn_pixels({"shield": 5.0})
    three = count_drawn_pixels({"shield": 5.0, "double": 5.0, "magnet": 5.0})
    assert three > one
