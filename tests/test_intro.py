# tests/test_intro.py : vérifie la scène d'introduction (T21)
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame

from capycalypse import config
from capycalypse.ui.app import App
from capycalypse.ui.scenes.intro import IntroScene, LINES
from capycalypse.ui.scenes.play import PlayScene


def make_intro():
    app = App()
    intro = IntroScene(app)
    app.change_scene(intro)
    return app, intro


def test_le_texte_monte_avec_le_temps():
    app, intro = make_intro()
    start_y = intro.y
    intro.update(1.0)
    assert intro.y < start_y


def test_espace_passe_l_intro_et_lance_la_partie():
    app, intro = make_intro()
    intro.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert app.intro_seen is True
    assert isinstance(app.scene, PlayScene)


def test_la_fin_du_texte_lance_la_partie():
    app, intro = make_intro()
    # Fait défiler assez longtemps pour dépasser toutes les lignes
    total_distance = intro.y + len(LINES) * config.LINE_SPACING + 100
    intro.update(total_distance / config.SCROLL_SPEED)
    assert app.intro_seen is True
    assert isinstance(app.scene, PlayScene)


def test_draw_affiche_sans_erreur():
    app, intro = make_intro()
    intro.update(0.5)
    intro.draw(app.screen)
