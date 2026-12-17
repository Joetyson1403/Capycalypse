import math

import pygame

from capycalypse.ui import assets

WHITE = (255, 255, 255)                                                    # Couleur du score
GOLD = (255, 210, 63)                                                      # Couleur des pièces
BLACK = (0, 0, 0)                                                          # Couleur de l'ombre
RED = (255, 70, 70)                                                        # Couleur d'un bonus presque terminé

# Image à afficher pour chaque effet de world.effects (T32)
EFFECT_ICONS = {
    "shield": "shield_0.png",
    "double": "double_coins_0.png",
    "magnet": "magnet_0.png",
}


class Hud:
    """Affiche le score, les pièces et les bonus actifs en haut de l'écran pendant la partie."""

    def __init__(self):
        self.font = pygame.font.Font(None, 48)                             # Police par défaut, taille 48

    def text(self, screen, text, x, y, color):
        """Écrit un texte avec une ombre, pour rester lisible sur le décor."""
        shadow = self.font.render(text, True, BLACK)                       # L'ombre : le texte en noir (True = bords lissés)
        screen.blit(shadow, (x + 2, y + 2))                                # Décalée de 2 pixels en bas à droite
        front = self.font.render(text, True, color)                        # Le même texte, en couleur
        screen.blit(front, (x, y))                                         # Dessiné après, donc par-dessus l'ombre

    def draw(self, screen, world):
        """Dessine le score, les pièces et les bonus actifs, appelé à chaque image."""
        score = world.score                                                # Distance parcourue en mètres (T24)
        coins = world.coins_collected                                      # Pièces ramassées pendant la partie (T23)
        self.text(screen, f"SCORE : {score:05d} m", 20, 16, WHITE)         # 05d = 5 chiffres, ex. 00012
        self.text(screen, f"PIECES : {coins:02d}", 420, 16, GOLD)          # 02d = 2 chiffres, ex. 03
        self.draw_effects(screen, world.effects)                           # Bonus actifs, sous le score (T32)

    def draw_effects(self, screen, effects):
        """Dessine chaque bonus actif : son image et les secondes restantes."""
        x = 20
        for name, icon in EFFECT_ICONS.items():
            if name not in effects:                                        # Bonus pas actif : on ne l'affiche pas
                continue
            seconds = math.ceil(effects[name])                             # Arrondi vers le haut : 4.2 s s'affiche 5 s
            color = RED if seconds <= 2 else WHITE                         # Rouge quand l'effet est presque fini
            screen.blit(assets.image(icon, (40, 40)), (x, 60))
            self.text(screen, f"{seconds} s", x + 50, 64, color)
            x += 130                                                       # Le bonus suivant se place à droite
