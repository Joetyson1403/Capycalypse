from capycalypse import config
from capycalypse.logic.entity import Entity
from capycalypse.logic.world import World


def test_la_distance_augmente_avec_la_vitesse():
    world = World()
    world.update(1.0)                                 # 1 seconde à 400 px/s
    assert world.distance_px == config.START_SPEED    # = 400


def test_le_temps_avance():
    world = World()
    world.update(0.5)
    world.update(0.5)
    assert world.time == 1.0


def test_rien_ne_bouge_apres_game_over():
    world = World()
    world.game_over = True
    world.update(1.0)
    assert world.distance_px == 0

# Faux obstacle pour tester
class FakeObstacle(Entity):

    def update(self, dt, scroll_speed):
        self.active = False


def test_les_obstacles_inactifs_sont_supprimes():
    world = World()
    world.obstacles.append(FakeObstacle(0, 0, 10, 10))
    world.update(0.016)
    assert world.obstacles == []

def test_le_score_est_en_metres():
    world = World()
    world.distance_px = 1000
    assert world.score == 20        # 1000 px / 50 px par mètre


def test_le_monde_commence_sur_terre():
    world = World()
    assert world.stage == "earth"   # Au départ (0 m), on est sur Terre


def test_le_monde_change_avec_la_distance():
    world = World()
    world.distance_px = 1200 * config.PIXELS_PER_METER      # 1200 m → ciel
    assert world.stage == "sky"

    world.distance_px = 2600 * config.PIXELS_PER_METER      # 2600 m → espace
    assert world.stage == "space"


def test_le_decor_evolutif_fait_le_fondu_en_1_seconde():
    import os
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    import pygame
    from capycalypse.ui.background import EvolvingBackground

    pygame.init()
    screen = pygame.Surface((config.WIDTH, config.HEIGHT))
    bg = EvolvingBackground()

    assert bg.current_stage == "earth"

    # Début du passage vers le ciel : fondu en cours
    bg.update(0.5, 400, "sky")
    assert bg.next_stage == "sky"
    bg.draw(screen)

    # Après 1 seconde au total : le fondu est fini, le ciel est le décor actif
    bg.update(0.6, 400, "sky")
    assert bg.current_stage == "sky"
    assert bg.next_stage is None
    bg.draw(screen)
