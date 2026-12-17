import os
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame

from capycalypse import config
from capycalypse.logic.world import World
from capycalypse.ui.app import App
from capycalypse.ui.scenes.game_over import GameOverScene
from capycalypse.ui.scenes.menu import MenuScene
from capycalypse.ui.scenes.play import PlayScene


def make_scene(tmp_path, distance_meters=0, coins=0):
    app = App(save_path=tmp_path / "save.json")
    world = World()
    world.distance_px = distance_meters * config.PIXELS_PER_METER
    world.coins_collected = coins
    scene = GameOverScene(app, world)
    app.change_scene(scene)
    return app, scene


def press(scene, key):
    scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))


def test_entree_sur_rejouer_relance_une_partie(tmp_path):
    app, scene = make_scene(tmp_path)
    press(scene, pygame.K_RETURN)
    assert isinstance(app.scene, PlayScene)


def test_espace_ne_relance_pas_accidentellement_la_partie(tmp_path):
    # ESPACE est ignoré sur Game Over : seul ENTRÉE (ou R) relance la partie
    app, scene = make_scene(tmp_path)
    press(scene, pygame.K_SPACE)
    assert app.scene is scene


def test_bas_puis_entree_retourne_au_menu(tmp_path):
    app, scene = make_scene(tmp_path)
    press(scene, pygame.K_DOWN)
    press(scene, pygame.K_RETURN)
    assert isinstance(app.scene, MenuScene)


def test_quitter_arrete_le_jeu(tmp_path):
    app, scene = make_scene(tmp_path)
    press(scene, pygame.K_UP)                                       # Depuis "Rejouer", haut → "Quitter" (boucle)
    press(scene, pygame.K_RETURN)
    assert app.running is False


def test_draw_ne_plante_pas(tmp_path):
    app, scene = make_scene(tmp_path, distance_meters=50)
    scene.draw(app.screen)


def test_nouveau_record_est_detecte_et_survit_a_la_fermeture(tmp_path):
    save_file = tmp_path / "save.json"
    app, scene = make_scene(tmp_path, distance_meters=140, coins=7)
    assert scene.new_record is True
    assert app.save.data["best_score"] == 140
    assert app.save.data["coins"] == 7

    # On simule la fermeture et la réouverture du jeu
    reloaded_app = App(save_path=save_file)
    assert reloaded_app.save.data["best_score"] == 140
    assert reloaded_app.save.data["coins"] == 7


def test_score_plus_bas_n_affiche_pas_nouveau_record_mais_cumule_les_pieces(tmp_path):
    app, first_scene = make_scene(tmp_path, distance_meters=200, coins=5)
    assert first_scene.new_record is True

    # Deuxième partie sur la même app avec un score plus bas
    world2 = World()
    world2.distance_px = 80 * config.PIXELS_PER_METER
    world2.coins_collected = 3
    second_scene = GameOverScene(app, world2)

    assert second_scene.new_record is False
    assert app.save.data["best_score"] == 200
    assert app.save.data["coins"] == 8
