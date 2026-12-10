# capycalypse/logic/coin.py
from capycalypse.logic.entity import Entity


class Coin(Entity):
    def __init__(self, x, y, value=1):
        super().__init__(x, y, 28, 28)
        self.value = value                # combien la pièce rapporte

    def update(self, dt, scroll_speed):
        self.x -= scroll_speed * dt       # avance vers la gauche comme le décor
        if self.x + self.width < 0:       # sortie à gauche : à supprimer
            self.active = False
