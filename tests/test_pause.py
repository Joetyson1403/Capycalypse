# tests/test_pause.py : vérifie la mise en pause et la navigation du menu Pause
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

from capycalypse.ui.app import App
from capycalypse.ui.scenes.menu import MenuScene
from capycalypse.ui.scenes.play import PlayScene


def make_play(tmp_path):
    app = App(save_path=tmp_path / "save.json")
    scene = PlayScene(app)
    app.change_scene(scene)
    return app, scene


def press(scene, key):
    scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))


def test_echap_et_p_basculent_la_pause(tmp_path):
    app, scene = make_play(tmp_path)
    assert scene.paused is False

    press(scene, pygame.K_ESCAPE)
    assert scene.paused is True

    press(scene, pygame.K_p)
    assert scene.paused is False


def test_en_pause_le_monde_est_fige(tmp_path):
    app, scene = make_play(tmp_path)
    scene.update(0.2)
    dist_avant = scene.world.distance_px
    time_avant = scene.world.time

    press(scene, pygame.K_p)
    scene.update(1.0)
    assert scene.world.distance_px == dist_avant
    assert scene.world.time == time_avant


def test_menu_pause_reprendre_recommencer_et_menu(tmp_path):
    # Reprendre
    app, scene = make_play(tmp_path)
    press(scene, pygame.K_ESCAPE)
    press(scene, pygame.K_RETURN)
    assert scene.paused is False

    # Recommencer crée une nouvelle PlayScene
    press(scene, pygame.K_ESCAPE)
    press(scene, pygame.K_DOWN)
    press(scene, pygame.K_RETURN)
    assert isinstance(app.scene, PlayScene)
    assert app.scene is not scene

    # Menu ramène au MenuScene
    scene2 = app.scene
    press(scene2, pygame.K_ESCAPE)
    press(scene2, pygame.K_UP)
    press(scene2, pygame.K_RETURN)
    assert isinstance(app.scene, MenuScene)


def test_draw_en_pause_ne_plante_pas(tmp_path):
    app, scene = make_play(tmp_path)
    press(scene, pygame.K_p)
    scene.draw(app.screen)
