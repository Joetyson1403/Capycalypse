# Tests de la musique et des effets sonores (T36).
# Chaque test suit 3 étapes : préparer, agir, vérifier.
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"   # pygame sans vraie fenêtre (à mettre AVANT d'importer pygame)
os.environ["SDL_AUDIODRIVER"] = "dummy"   # ... et sans vraie carte son

import pygame
import pytest

from capycalypse.logic.coin import Coin
from capycalypse.logic.obstacles import Missile
from capycalypse.ui.app import App
from capycalypse.ui.assets import ASSETS_DIR
from capycalypse.ui.audio import MUSIC, SOUNDS, Audio
from capycalypse.ui.scenes.game_over import GameOverScene
from capycalypse.ui.scenes.play import PlayScene
from capycalypse.ui.scenes.scene import Scene

DT = 1 / 60  # une image à 60 FPS


class FakeAudio:
    # Faux Audio : note les sons demandés au lieu de les jouer
    def __init__(self):
        self.played = []

    def play(self, name):
        self.played.append(name)


class FakeSound:
    # Faux son : compte combien de fois il est joué
    def __init__(self):
        self.count = 0

    def play(self):
        self.count += 1


@pytest.fixture
def app(tmp_path):
    return App(save_path=tmp_path / "save.json")


def press_m(app):
    app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m))


# --- Classe Audio ---

def test_tous_les_fichiers_existent():
    for filename in SOUNDS.values():
        assert (ASSETS_DIR / "sounds" / filename).is_file()
    assert (ASSETS_DIR / "music" / MUSIC).is_file()


def test_play_joue_le_bon_son():
    audio = Audio()
    audio.sounds = {"coin": FakeSound(), "hit": FakeSound()}
    audio.play("coin")
    assert audio.sounds["coin"].count == 1
    assert audio.sounds["hit"].count == 0


def test_play_ignore_un_message_inconnu():
    Audio().play("message_sans_son")      # ne doit pas planter


def test_aucun_son_quand_c_est_coupe():
    audio = Audio()
    audio.sounds = {"coin": FakeSound()}
    audio.toggle_mute()
    audio.play("coin")
    assert audio.sounds["coin"].count == 0


def test_le_jeu_marche_sans_carte_son(monkeypatch):
    # Préparer : le mixer refuse de démarrer
    def broken_init():
        raise pygame.error("pas de carte son")
    monkeypatch.setattr(pygame.mixer, "init", broken_init)

    # Agir + vérifier : rien ne plante
    audio = Audio()
    audio.play_music()
    audio.play("coin")
    audio.toggle_mute()
    assert audio.enabled is False


# --- Touche M ---

def test_m_coupe_puis_remet_le_son(app):
    app.change_scene(Scene(app))
    press_m(app)
    assert app.audio.muted is True
    press_m(app)
    assert app.audio.muted is False


def test_m_met_la_musique_en_pause(app):
    app.change_scene(Scene(app))
    app.audio.play_music()
    assert pygame.mixer.music.get_busy()
    press_m(app)
    assert not pygame.mixer.music.get_busy()
    press_m(app)
    assert pygame.mixer.music.get_busy()
    pygame.mixer.music.stop()


# --- PlayScene lit world.events ---

def test_ramasser_une_piece_joue_un_son(app):
    # Préparer : une pièce sur le joueur
    app.audio = FakeAudio()
    scene = PlayScene(app)
    scene.world.coins.append(Coin(scene.world.player.x, scene.world.player.y))

    # Agir : deux images
    scene.update(DT)
    scene.update(DT)

    # Vérifier : un seul son, et la liste est vidée
    assert app.audio.played == ["coin"]
    assert scene.world.events == []


def test_le_choc_joue_un_son_avant_le_game_over(app):
    # Préparer : un missile sur le joueur
    app.audio = FakeAudio()
    scene = PlayScene(app)
    app.change_scene(scene)
    scene.world.obstacles.append(Missile(scene.world.player.x, scene.world.player.y))

    # Agir : choc immédiat → son joué et chute du capybara déclenchée
    scene.update(DT)
    assert app.audio.played == ["hit"]
    assert scene._dying is True

    # Fin de la chute du capybara → passage sur l'écran Game Over
    for _ in range(90):
        if isinstance(app.scene, GameOverScene):
            break
        scene.update(DT)
    assert isinstance(app.scene, GameOverScene)
