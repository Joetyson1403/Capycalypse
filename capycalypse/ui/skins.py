# capycalypse/ui/skins.py
"""Liste des skins du capybara : nom affiché, prix en pièces et images d'animation (T44)."""

SKINS = {
    "classic": {"name": "Classique", "price": 0, "frames": ["capybara_0.png", "capybara_1.png"]},
    "gold": {"name": "Doré", "price": 100, "frames": ["capybara_gold_0.png", "capybara_gold_1.png"]},
    "astronaut": {"name": "Astronaute", "price": 250, "frames": ["capybara_astronaut_0.png", "capybara_astronaut_1.png"]},
    "robot": {"name": "Robot", "price": 500, "frames": ["capybara_robot_0.png", "capybara_robot_1.png"]},
}


def skin_frames(skin):
    """Renvoie les images d'un skin (celles du classique si le skin n'existe pas)."""
    if skin not in SKINS:
        skin = "classic"
    return SKINS[skin]["frames"]
