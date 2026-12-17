# tests/test_powerups.py
# Tests des objets à effet (T33) : bouclier, pièces x2 et aimant.
# Chaque test suit 3 étapes : préparer, agir, vérifier.

from capycalypse.logic.coin import Coin
from capycalypse.logic.obstacles import Missile
from capycalypse.logic.powerups import DoubleCoins, Magnet, Shield
from capycalypse.logic.world import World


# --- Bouclier ---

def test_le_bouclier_absorbe_une_collision():
    # Préparer : un joueur avec un bouclier, et un missile sur lui
    world = World()
    Shield(0, 0).apply(world)
    p = world.player
    world.obstacles.append(Missile(p.x, p.y))

    # Agir
    world.update(0.001)

    # Vérifier : la partie continue, et le bouclier est utilisé
    assert not world.game_over
    assert "shield" not in world.effects


def test_sans_bouclier_la_collision_termine_la_partie():
    # Préparer : le même missile, mais sans bouclier
    world = World()
    p = world.player
    world.obstacles.append(Missile(p.x, p.y))

    # Agir
    world.update(0.001)

    # Vérifier
    assert world.game_over


# --- Durée des effets ---

def test_un_effet_expire():
    # On vérifie la même chose pour les 3 objets
    for powerup_class in [Shield, DoubleCoins, Magnet]:
        # Préparer
        world = World()
        powerup_class(0, 0).apply(world)
        assert len(world.effects) == 1        # l'effet est bien actif au départ

        # Agir : un peu plus que la durée de l'effet
        world.update(powerup_class.DURATION + 0.1)

        # Vérifier
        assert world.effects == {}


def test_un_effet_reste_actif_avant_la_fin():
    # Préparer
    world = World()
    Shield(0, 0).apply(world)

    # Agir : 1 seconde seulement
    world.update(1.0)

    # Vérifier : le bouclier est toujours là, avec 1 seconde de moins
    assert world.effects["shield"] == Shield.DURATION - 1.0


# --- Ramassage ---

def test_ramasser_un_objet_active_son_effet():
    # Préparer : un bouclier posé sur le joueur
    world = World()
    p = world.player
    world.powerups.append(Shield(p.x, p.y))

    # Agir
    world.update(0.001)

    # Vérifier : l'effet est actif, et l'objet a disparu de l'écran
    assert "shield" in world.effects
    assert world.powerups == []


# --- Pièces x2 ---

def test_une_piece_rapporte_2_avec_les_pieces_x2():
    # Préparer : l'effet x2, et une pièce sur le joueur
    world = World()
    DoubleCoins(0, 0).apply(world)
    p = world.player
    world.coins.append(Coin(p.x, p.y))

    # Agir
    world.update(0.001)

    # Vérifier
    assert world.coins_collected == 2


# --- Aimant ---

def test_l_aimant_attire_une_piece_proche():
    # Préparer : une pièce 200 px au-dessus du joueur (l'aimant agit à moins de 250 px)
    world = World()
    Magnet(0, 0).apply(world)
    p = world.player
    coin = Coin(p.x, p.y - 200)
    world.coins.append(coin)
    start_y = coin.y

    # Agir
    world.update(0.01)

    # Vérifier : la pièce est descendue vers le joueur
    assert coin.y > start_y


def test_l_aimant_n_attire_pas_une_piece_loin():
    # Préparer : une pièce à 300 px, trop loin pour l'aimant
    world = World()
    Magnet(0, 0).apply(world)
    p = world.player
    coin = Coin(p.x, p.y - 300)
    world.coins.append(coin)
    start_y = coin.y

    # Agir
    world.update(0.01)

    # Vérifier : sa hauteur n'a pas changé
    assert coin.y == start_y
