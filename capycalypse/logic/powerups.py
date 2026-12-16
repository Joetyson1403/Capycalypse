# capycalypse/logic/powerups.py
from capycalypse.logic.entity import Entity


class PowerUp(Entity):
    # Classe de base : tous les objets à effet en héritent
    DURATION = 5.0                        # durée de l'effet, en secondes

    def __init__(self, x, y):
        super().__init__(x, y, 40, 40)

    def update(self, dt, scroll_speed):
        self.x -= scroll_speed * dt       # avance vers la gauche comme une pièce
        if self.x + self.width < 0:       # sortie à gauche : à supprimer
            self.active = False

    def apply(self, world):
        raise NotImplementedError         # chaque enfant doit réécrire cette méthode


class Shield(PowerUp):
    # Bouclier : protège d'une collision
    DURATION = 8.0

    def apply(self, world):
        world.effects["shield"] = self.DURATION


class DoubleCoins(PowerUp):
    # Pièces x2 : chaque pièce ramassée rapporte le double
    def apply(self, world):
        world.effects["double"] = self.DURATION


class Magnet(PowerUp):
    # Aimant : attire les pièces proches vers le joueur
    def apply(self, world):
        world.effects["magnet"] = self.DURATION
