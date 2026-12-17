# tests/test_assets.py : vérifie les sprites, animations et hitboxes ajustées (T30)
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"

from capycalypse import config
from capycalypse.logic.coin import Coin
from capycalypse.logic.entity import Entity
from capycalypse.logic.obstacles import AtomicBomb, Bird, Laser, LaserDrone, Meteor, Missile
from capycalypse.logic.powerups import DoubleCoins, Magnet, Shield
from capycalypse.ui import assets
from capycalypse.ui.app import App
from capycalypse.ui.scenes.play import PlayScene, SPRITES, SPRITE_VARIANTS


def test_tous_les_sprites_et_variantes_se_chargent_et_sont_en_cache():
    App()
    all_names = set(SPRITES.values())
    for variants in SPRITE_VARIANTS.values():
        for frames in variants:
            all_names.update(frames)

    for sprite_name in all_names:
        first = assets.image(sprite_name, (40, 40))
        second = assets.image(sprite_name, (40, 40))
        assert first is second
        assert first.get_size() == (40, 40)


def test_play_scene_dessine_toutes_les_entites_et_animations_sans_erreur():
    app = App()
    scene = PlayScene(app)
    scene.world.coins.append(Coin(300, 200))
    scene.world.powerups.extend([Shield(350, 200), DoubleCoins(400, 200), Magnet(450, 200)])

    laser_active = Laser(0, 250)
    laser_active.update(1.5, 0)

    scene.world.obstacles.extend([
        Bird(500, 150),
        Bird(550, 200),
        Missile(600, 220),
        Missile(config.WIDTH + 200, 320),
        Meteor(700, 100),
        AtomicBomb(800, 50),
        Laser(0, 180),
        laser_active,
        LaserDrone(900, 0),
    ])

    for _ in range(5):
        scene.world.time += 0.15
        scene.draw(app.screen)


def test_hitbox_missile_exclut_la_flamme():
    missile = Missile(100, 100)
    # Un objet placé uniquement sur la flamme à l'arrière droit du missile ne doit pas toucher
    flamme = Entity(missile.x + missile.width - 10, missile.y + 10, 8, 8)
    coque = Entity(missile.x + 20, missile.y + 10, 8, 8)
    assert missile.collides(flamme) is False
    assert missile.collides(coque) is True


def test_toutes_les_variantes_apparaissent_en_jeu():
    app = App()
    scene = PlayScene(app)

    missiles = [Missile(500, 100), Missile(600, 200)]
    missile_sprites = {scene._sprite_name_for(m) for m in missiles}
    assert len(missile_sprites) == 2

    bombs = [AtomicBomb(500, 50), AtomicBomb(600, 50)]
    bomb_sprites = {scene._sprite_name_for(b) for b in bombs}
    assert len(bomb_sprites) == 2
