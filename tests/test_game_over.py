import os
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
from capycalypse.ui.app import App
from capycalypse.logic.world import World
from capycalypse.ui.scenes.game_over import GameOverScene
from capycalypse.ui.scenes.play import PlayScene
from capycalypse.ui.scenes.menu import MenuScene


def make_scene():
    app = App()
    scene = GameOverScene(app, World())
    app.change_scene(scene)
    return app, scene


def press(scene, key):
    scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))


def test_entree_sur_rejouer_relance_une_partie():
    app, scene = make_scene()
    press(scene, pygame.K_RETURN)
    assert isinstance(app.scene, PlayScene)


def test_bas_puis_entree_retourne_au_menu():
    app, scene = make_scene()
    press(scene, pygame.K_DOWN)
    press(scene, pygame.K_RETURN)
    assert isinstance(app.scene, MenuScene)


def test_quitter_arrete_le_jeu():
    app, scene = make_scene()
    press(scene, pygame.K_UP)                                       # Depuis "Rejouer", haut → "Quitter" (boucle)
    press(scene, pygame.K_RETURN)
    assert app.running == False


def test_draw_ne_plante_pas():
    app, scene = make_scene()
    scene.draw(app.screen)