# Tests du mode debug (touche F3 : affiche les hitbox).
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"   # pygame sans vraie fenêtre (à mettre AVANT d'importer pygame)
os.environ["SDL_AUDIODRIVER"] = "dummy"   # ... et sans vraie carte son

import pygame
import pytest

from capycalypse.logic.obstacles import Bird
from capycalypse.ui.app import App
from capycalypse.ui.scenes.play import PlayScene

RED = (255, 0, 0)
GREEN = (0, 255, 0)


@pytest.fixture
def app(tmp_path):
    app = App(save_path=tmp_path / "save.json")
    app.change_scene(PlayScene(app))
    return app


def press_f3(app):
    app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F3))


def corner_color(app, entity):
    # Couleur du pixel en haut à gauche de la hitbox
    x, y, _, _ = entity.hitbox()
    return tuple(app.screen.get_at((int(x), int(y))))[:3]


def test_f3_active_puis_desactive_le_mode_debug(app):
    assert app.debug is False
    press_f3(app)
    assert app.debug is True
    press_f3(app)
    assert app.debug is False


def test_les_hitbox_sont_dessinees_seulement_en_mode_debug(app):
    # Préparer
    world = app.scene.world
    bird = Bird(600, 300)
    world.obstacles.append(bird)

    # Sans debug : pas de contour
    app.scene.draw(app.screen)
    assert corner_color(app, bird) != RED
    assert corner_color(app, world.player) != GREEN

    # Avec debug : le contour est exactement sur la hitbox
    press_f3(app)
    app.scene.draw(app.screen)
    assert corner_color(app, bird) == RED
    assert corner_color(app, world.player) == GREEN
