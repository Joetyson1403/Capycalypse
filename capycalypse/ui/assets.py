# capycalypse/ui/assets.py
from pathlib import Path

import pygame

ASSETS_DIR = Path(__file__).resolve().parent.parent.parent / "assets"
_cache = {}


def image(name, size=None):
    """Charge une image PNG depuis assets/images/ et la garde en cache."""
    key = (name, size)
    if key not in _cache:
        img = pygame.image.load(ASSETS_DIR / "images" / name)
        if pygame.display.get_surface() is not None:
            img = img.convert_alpha()
        if size is not None:
            img = pygame.transform.scale(img, size)
        _cache[key] = img
    return _cache[key]
