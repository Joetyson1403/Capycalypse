# tests/test_shop.py : vérifie la boutique de skins (T44)
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"   # pygame sans vraie fenêtre (AVANT d'importer pygame)

import pygame

from capycalypse.ui import assets
from capycalypse.ui.app import App
from capycalypse.ui.scenes.menu import MenuScene
from capycalypse.ui.scenes.play import PlayScene
from capycalypse.ui.scenes.shop import ShopScene
from capycalypse.ui.skins import SKINS, skin_frames


def press(scene, key):
    """Simule l'appui sur une touche."""
    scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))


def make_shop(tmp_path, coins):
    app = App(save_path=tmp_path / "save.json")
    app.save.data["coins"] = coins
    shop = ShopScene(app)
    app.change_scene(shop)
    return app, shop


def test_le_menu_ouvre_la_boutique(tmp_path):
    app = App(save_path=tmp_path / "save.json")
    menu = MenuScene(app)
    menu.selected = MenuScene.OPTIONS.index("Boutique")
    press(menu, pygame.K_RETURN)
    assert isinstance(app.scene, ShopScene)


def test_echap_revient_au_menu(tmp_path):
    app, shop = make_shop(tmp_path, coins=0)
    press(shop, pygame.K_ESCAPE)
    assert isinstance(app.scene, MenuScene)


def test_acheter_un_skin_le_debloque_et_l_equipe(tmp_path):
    gold_price = SKINS["gold"]["price"]
    app, shop = make_shop(tmp_path, coins=gold_price + 50)
    press(shop, pygame.K_RIGHT)               # Classique → Doré (Palier 1)
    press(shop, pygame.K_RETURN)
    assert app.save.data["coins"] == 50
    assert app.save.data["current_skin"] == "gold"


def test_pas_assez_de_pieces(tmp_path):
    gold_price = SKINS["gold"]["price"]
    app, shop = make_shop(tmp_path, coins=40)
    press(shop, pygame.K_RIGHT)
    press(shop, pygame.K_RETURN)
    assert app.save.data["coins"] == 40
    assert app.save.data["current_skin"] == "classic"
    assert str(gold_price - 40) in shop.message


def test_reprendre_un_skin_deja_debloque_est_gratuit(tmp_path):
    gold_price = SKINS["gold"]["price"]
    app, shop = make_shop(tmp_path, coins=gold_price)
    press(shop, pygame.K_RIGHT)
    press(shop, pygame.K_RETURN)              # achète le Doré
    press(shop, pygame.K_LEFT)
    press(shop, pygame.K_RETURN)              # reprend le Classique
    assert app.save.data["current_skin"] == "classic"
    press(shop, pygame.K_RIGHT)
    press(shop, pygame.K_RETURN)              # reprend le Doré sans payer
    assert app.save.data["current_skin"] == "gold"
    assert app.save.data["coins"] == 0


def test_le_clic_achete_aussi(tmp_path):
    gold_price = SKINS["gold"]["price"]
    app, shop = make_shop(tmp_path, coins=gold_price)
    click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=shop.card_rects[1].center)
    shop.handle_event(click)
    assert app.save.data["current_skin"] == "gold"


def test_les_paliers_de_skins_sont_strictement_croissants():
    prices = [info["price"] for info in SKINS.values()]
    assert prices == sorted(prices)
    assert len(set(prices)) == len(prices)
    assert prices[-1] >= 4000


def test_la_partie_utilise_le_skin_choisi(tmp_path):
    app, shop = make_shop(tmp_path, coins=500)
    app.save.buy("robot", 500)
    app.save.select_skin("robot")
    scene = PlayScene(app)
    assert scene._sprite_name_for(scene.world.player) in SKINS["robot"]["frames"]


def test_un_skin_inconnu_donne_le_classique():
    assert skin_frames("n_existe_pas") == SKINS["classic"]["frames"]


def test_toutes_les_images_se_chargent_et_la_boutique_se_dessine(tmp_path):
    app, shop = make_shop(tmp_path, coins=100)
    for skin in SKINS:
        for name in skin_frames(skin):
            assert assets.image(name).get_size() == (96, 72)

    # On passe sur chaque carte, avec un message affiché, et on dessine
    for _ in SKINS:
        press(shop, pygame.K_RIGHT)
        press(shop, pygame.K_RETURN)
        shop.update(0.2)
        shop.draw(app.screen)
