# Tests des pièces (T22) et de leur ramassage (T23).
# Chaque test suit 3 étapes : préparer, agir, vérifier.
# On passe random.Random(42) au Spawner : le hasard est toujours le même, donc les tests aussi.

import random

from capycalypse import config
from capycalypse.logic.coin import Coin
from capycalypse.logic.spawner import Spawner
from capycalypse.logic.world import World


def test_une_piece_vaut_1_par_defaut():
    assert Coin(0, 0).value == 1


def test_une_piece_avance_vers_la_gauche():
    # Préparer
    coin = Coin(500, 100)

    # Agir : 1 seconde à 400 px/s
    coin.update(1, 400)

    # Vérifier : elle a reculé de 400 px
    assert coin.x == 100


def test_une_piece_sortie_a_gauche_est_desactivee():
    # Préparer : une pièce tout au bord gauche
    coin = Coin(0, 100)

    # Agir : elle avance encore un peu
    coin.update(1, 400)

    # Vérifier : elle est marquée « à supprimer »
    assert coin.active is False


def test_un_groupe_contient_8_pieces_a_droite():
    # Agir
    coins = Spawner(random.Random(42)).create_coin_group()

    # Vérifier : 8 pièces, toutes à droite de l'écran (pas encore visibles)
    assert len(coins) == 8
    assert all(c.x >= config.WIDTH for c in coins)


def test_les_pieces_restent_dans_l_ecran():
    # Préparer
    spawner = Spawner(random.Random(42))
    ground_top = config.HEIGHT - config.GROUND_HEIGHT

    # Agir + vérifier sur 200 groupes (lignes et vagues)
    for _ in range(200):
        for coin in spawner.create_coin_group():
            assert coin.y >= 0
            assert coin.y + coin.height <= ground_top


def test_il_y_a_des_lignes_et_des_vagues():
    # Préparer
    spawner = Spawner(random.Random(42))
    lines = 0
    waves = 0

    # Agir : 50 groupes
    for _ in range(50):
        heights = {c.y for c in spawner.create_coin_group()}
        if len(heights) == 1:   # toutes à la même hauteur = ligne
            lines += 1
        else:                   # hauteurs différentes = vague
            waves += 1

    # Vérifier : les deux motifs apparaissent
    assert lines > 0
    assert waves > 0


# --- T23 : ramasser les pièces ---

def test_ramasser_une_piece_augmente_le_compteur():
    # Préparer : une pièce posée exactement sur le joueur
    world = World()
    p = world.player
    world.coins.append(Coin(p.x, p.y))

    # Agir : une toute petite image
    world.update(0.001)

    # Vérifier : le compteur a augmenté et la pièce a disparu
    assert world.coins_collected == 1
    assert world.coins == []


def test_ramasser_une_piece_envoie_l_evenement_coin():
    # Préparer
    world = World()
    p = world.player
    world.coins.append(Coin(p.x, p.y))

    # Agir
    world.update(0.001)

    # Vérifier : l'interface pourra jouer le son de la pièce (T36)
    assert "coin" in world.events


def test_une_piece_loin_du_joueur_n_est_pas_ramassee():
    # Préparer : une pièce tout à droite de l'écran
    world = World()
    world.coins.append(Coin(config.WIDTH, 100))

    # Agir
    world.update(0.001)

    # Vérifier : rien n'a été ramassé, la pièce est toujours là
    assert world.coins_collected == 0
    assert len(world.coins) == 1
