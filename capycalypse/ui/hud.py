import pygame

WHITE = (255, 255, 255)                                                    # Couleur du score
GOLD = (255, 210, 63)                                                      # Couleur des pièces
BLACK = (0, 0, 0)                                                          # Couleur de l'ombre


class Hud:
    """Affiche le score et le nombre de pièces en haut de l'écran pendant la partie."""

    def __init__(self):
        self.font = pygame.font.Font(None, 48)                             # Police par défaut, taille 48

    def text(self, screen, text, x, y, color):
        """Écrit un texte avec une ombre, pour rester lisible sur le décor."""
        shadow = self.font.render(text, True, BLACK)                       # L'ombre : le texte en noir (True = bords lissés)
        screen.blit(shadow, (x + 2, y + 2))                                # Décalée de 2 pixels en bas à droite
        front = self.font.render(text, True, color)                        # Le même texte, en couleur
        screen.blit(front, (x, y))                                         # Dessiné après, donc par-dessus l'ombre

    def draw(self, screen, world):
        """Dessine le score et les pièces, appelé à chaque image."""
        score = world.score                                                # Distance parcourue en mètres (T24)
        coins = world.coins_collected                                      # Pièces ramassées pendant la partie (T23)
        self.text(screen, f"SCORE : {score:05d} m", 20, 16, WHITE)         # 05d = 5 chiffres, ex. 00012
        self.text(screen, f"PIECES : {coins:02d}", 420, 16, GOLD)          # 02d = 2 chiffres, ex. 03