# capycalypse/ui/trail.py
from collections import deque  # Liste à taille maximale fixe : oublie automatiquement les plus anciens points

import pygame

# Les 6 couleurs de la traînée arc-en-ciel (de haut en bas)
COLORS = [
    (255, 77, 109),   # Rouge / rose
    (255, 122, 26),   # Orange
    (255, 210, 63),   # Jaune
    (123, 214, 106),  # Vert
    (92, 200, 255),   # Bleu clair
    (181, 123, 255),  # Violet
]
BAND = 5  # Hauteur d'une bande de couleur, en pixels (6 × 5 = 30 px au total)


class RainbowTrail:
    """Traînée arc-en-ciel de 6 couleurs qui suit le capybara de façon fluide (T35)."""

    def __init__(self, length=40):
        # Mémorise au plus « length » positions (x, y) derrière le joueur
        self.points = deque(maxlen=length)

    def update(self, dt, player, scroll_speed):
        """Décale les anciens points vers la gauche et ajoute la position actuelle du capybara."""
        # 1. Tous les points déjà enregistrés reculent avec le décor
        shifted = [(x - scroll_speed * dt, y) for x, y in self.points]
        self.points = deque(shifted, maxlen=self.points.maxlen)

        # 2. On ajoute un nouveau point juste derrière le corps du capybara
        self.points.append((player.x + 10, player.y + player.height / 2))

    def draw(self, screen):
        """Dessine les 6 bandes colorées entre les points (à appeler AVANT le capybara)."""
        if not self.points:
            return

        total_height = len(COLORS) * BAND            # Hauteur totale de l'arc-en-ciel (30 px)
        half_height = total_height / 2               # Pour centrer les bandes autour de y
        pts = list(self.points)

        for idx, (x, y) in enumerate(pts):
            # Largeur du segment : couvre jusqu'au point suivant pour éviter les trous à haute vitesse
            if idx + 1 < len(pts):
                seg_width = max(7, int(pts[idx + 1][0] - x) + 2)
            else:
                seg_width = 7

            top_y = round(y - half_height)
            rx = round(x)
            for i, color in enumerate(COLORS):
                pygame.draw.rect(screen, color, (rx, top_y + i * BAND, seg_width, BAND))
