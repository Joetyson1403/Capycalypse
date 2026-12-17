# capycalypse/ui/hud.py
import math

import pygame

from capycalypse.logic.powerups import DoubleCoins, Magnet, Shield
from capycalypse.ui import assets

WHITE = (255, 255, 255)                                                    # Couleur du score
GOLD = (255, 210, 63)                                                      # Couleur des pièces
BLACK = (0, 0, 0)                                                          # Couleur de l'ombre
RED = (255, 70, 70)                                                        # Couleur d'un bonus presque terminé
MUTED = (205, 196, 200)                                                    # Couleur discrète du record

# Image, durée maximale et couleur de jauge pour chaque effet de world.effects (T32)
EFFECT_META = {
    "shield": ("shield_0.png", Shield.DURATION, (92, 224, 255)),
    "double": ("double_coins_0.png", DoubleCoins.DURATION, (255, 210, 63)),
    "magnet": ("magnet_0.png", Magnet.DURATION, (196, 130, 255)),
}

# Conservé pour compatibilité directe
EFFECT_ICONS = {name: meta[0] for name, meta in EFFECT_META.items()}


class Hud:
    """Affiche le score, les pièces, le record, les bonus actifs et l'état du son."""

    def __init__(self):
        self.font = pygame.font.Font(None, 46)                             # Score et pièces
        self.small_font = pygame.font.Font(None, 28)                       # Record, durées et badge MUET

    def text(self, screen, text, x, y, color, font=None):
        """Écrit un texte avec une ombre, pour rester lisible sur le décor."""
        used = font or self.font
        shadow = used.render(text, True, BLACK)                            # L'ombre : le texte en noir
        screen.blit(shadow, (x + 2, y + 2))                                # Décalée de 2 pixels en bas à droite
        front = used.render(text, True, color)                             # Le même texte, en couleur
        screen.blit(front, (x, y))                                         # Dessiné après, donc par-dessus l'ombre

    def draw(self, screen, world, best_score=0, muted=False):
        """Dessine le score, les pièces, le record et les bonus actifs."""
        score = world.score                                                # Distance parcourue en mètres (T24)
        coins = world.coins_collected                                      # Pièces ramassées pendant la partie (T23)

        # 1. Score en mètres
        self.text(screen, f"SCORE : {score:05d} m", 20, 14, WHITE)

        # 2. Compteur de pièces avec vraie icône de pièce animée
        coin_frame = int(world.time * 7) % 4
        coin_img = assets.image(f"coin_{coin_frame}.png", (32, 32))
        screen.blit(coin_img, (376, 14))
        self.text(screen, f"{coins:02d}", 416, 14, GOLD)

        # 3. Rappel discret du meilleur score à battre
        if best_score > 0:
            best_label = f"RECORD : {max(best_score, score)} m"
            best_col = GOLD if score > best_score else MUTED
            self.text(screen, best_label, 520, 22, best_col, font=self.small_font)

        # 4. Badge MUET si le joueur a coupé le son avec M
        if muted:
            badge = pygame.Surface((92, 28), pygame.SRCALPHA)
            pygame.draw.rect(badge, (24, 12, 16, 195), (0, 0, 92, 28), border_radius=6)
            pygame.draw.rect(badge, (*RED, 220), (0, 0, 92, 28), width=2, border_radius=6)
            lbl = self.small_font.render("MUET", True, RED)
            badge.blit(lbl, lbl.get_rect(center=(46, 14)))
            screen.blit(badge, (screen.get_width() - 112, 66))

        # 5. Bonus actifs avec mini-barre de temps restant
        self.draw_effects(screen, world.effects)

    def draw_effects(self, screen, effects):
        """Dessine chaque bonus actif : son icône, les secondes restantes et une mini-barre."""
        x = 20
        for name, (icon, max_duration, bar_color) in EFFECT_META.items():
            if name not in effects:                                        # Bonus pas actif : on ne l'affiche pas
                continue
            remaining = effects[name]
            seconds = math.ceil(remaining)                                 # Arrondi vers le haut : 4.2 s → 5 s
            color = RED if seconds <= 2 else WHITE                         # Rouge quand l'effet est presque fini

            screen.blit(assets.image(icon, (36, 36)), (x, 58))
            self.text(screen, f"{seconds} s", x + 44, 60, color, font=self.small_font)

            # Mini-barre de progression de la durée restante
            ratio = max(0.0, min(1.0, remaining / max_duration))
            bar_w = 72
            pygame.draw.rect(screen, (20, 14, 22), (x + 44, 86, bar_w, 7), border_radius=3)
            fill_col = RED if seconds <= 2 else bar_color
            pygame.draw.rect(screen, fill_col, (x + 44, 86, max(2, int(bar_w * ratio)), 7), border_radius=3)
            x += 136                                                       # Le bonus suivant se place à droite
