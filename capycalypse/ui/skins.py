# capycalypse/ui/skins.py
"""Liste des skins du capybara : paliers d'achat, prix en pièces et sprites d'animation (T44)."""

# 5 paliers progressifs : du skin gratuit jusqu'au skin légendaire Cosmique
SKINS = {
    "classic": {
        "name": "Classique",
        "tier": "DÉPART",
        "tier_color": (186, 174, 178),
        "price": 0,
        "frames": ["capybara_0.png", "capybara_1.png"],
    },
    "gold": {
        "name": "Doré",
        "tier": "PALIER 1",
        "tier_color": (255, 210, 63),
        "price": 350,
        "frames": ["capybara_gold_0.png", "capybara_gold_1.png"],
    },
    "astronaut": {
        "name": "Astronaute",
        "tier": "PALIER 2",
        "tier_color": (92, 200, 255),
        "price": 900,
        "frames": ["capybara_astronaut_0.png", "capybara_astronaut_1.png"],
    },
    "robot": {
        "name": "Robot",
        "tier": "PALIER 3",
        "tier_color": (255, 122, 26),
        "price": 2000,
        "frames": ["capybara_robot_0.png", "capybara_robot_1.png"],
    },
    "cosmic": {
        "name": "Cosmique",
        "tier": "LÉGENDAIRE",
        "tier_color": (196, 130, 255),
        "price": 4500,
        "frames": ["capybara_cosmic_0.png", "capybara_cosmic_1.png"],
    },
}


def skin_frames(skin):
    """Renvoie les images d'un skin (celles du classique si le skin n'existe pas)."""
    if skin not in SKINS:
        skin = "classic"
    return SKINS[skin]["frames"]


def has_affordable_locked_skin(save_data):
    """Renvoie True s'il existe au moins un skin encore verrouillé que le joueur peut acheter."""
    owned = set(save_data.get("skins", ["classic"]))
    coins = save_data.get("coins", 0)
    return any(skin not in owned and coins >= info["price"] for skin, info in SKINS.items())
