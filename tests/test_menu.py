# tests/test_menu.py : vérifie le menu principal (T19) et l'affichage du meilleur score (T27)
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"   # pygame sans vraie fenêtre (AVANT d'importer pygame)

import pygame

from capycalypse.ui.app import App
from capycalypse.ui.scenes.intro import IntroScene
from capycalypse.ui.scenes.menu import MenuScene
from capycalypse.ui.scenes.play import PlayScene


def press(menu, key):
    """Simule l'appui sur une touche dans le menu."""
    menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))


def make_menu(tmp_path=None):
    save_path = (tmp_path / "save.json") if tmp_path is not None else "save.json"
    app = App(save_path=save_path)
    menu = MenuScene(app)
    app.change_scene(menu)
    return app, menu


def test_le_menu_commence_sur_jouer(tmp_path):
    app, menu = make_menu(tmp_path)
    assert menu.selected == 0


def test_fleche_bas_descend(tmp_path):
    app, menu = make_menu(tmp_path)
    press(menu, pygame.K_DOWN)
    assert menu.selected == 1


def test_fleche_bas_apres_le_dernier_revient_en_haut(tmp_path):
    app, menu = make_menu(tmp_path)
    for _ in range(4):                      # 0 → 1 → 2 → 3 → 0
        press(menu, pygame.K_DOWN)
    assert menu.selected == 0


def test_fleche_haut_depuis_jouer_va_tout_en_bas(tmp_path):
    app, menu = make_menu(tmp_path)
    press(menu, pygame.K_UP)                # 0 → 3 (Quitter)
    assert menu.selected == 3


def test_entree_sur_jouer_lance_l_intro_la_premiere_fois(tmp_path):
    app, menu = make_menu(tmp_path)
    press(menu, pygame.K_RETURN)
    assert isinstance(app.scene, IntroScene)   # l'intro s'affiche avant la première partie


def test_entree_sur_jouer_lance_la_partie_si_intro_deja_vue(tmp_path):
    app, menu = make_menu(tmp_path)
    app.intro_seen = True
    press(menu, pygame.K_RETURN)
    assert isinstance(app.scene, PlayScene)   # la scène affichée est maintenant la partie


def test_entree_sur_quitter_ferme_le_jeu(tmp_path):
    app, menu = make_menu(tmp_path)
    press(menu, pygame.K_UP)                # va sur "Quitter"
    press(menu, pygame.K_RETURN)
    assert app.running is False


def test_meilleur_score_ouvre_et_ferme_l_ecran_du_record(tmp_path):
    app, menu = make_menu(tmp_path)
    app.save.submit_score(345)

    press(menu, pygame.K_DOWN)              # va sur "Meilleur score"
    press(menu, pygame.K_RETURN)
    assert menu.showing_best_score is True
    menu.draw(app.screen)                   # vérifie que l'affichage du record ne plante pas

    press(menu, pygame.K_ESCAPE)            # referme la vue du record
    assert menu.showing_best_score is False
