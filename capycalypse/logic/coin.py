# capycalypse/logic/coin.py
from capycalypse import config
from capycalypse.logic.entity import Entity


class Coin(Entity):
    def __init__(self, x, y, value=1):
        super().__init__(x, y, config.COIN_SIZE, config.COIN_SIZE)
        self.value = value                # combien la pièce rapporte

    def update(self, dt, scroll_speed):
        self.x -= scroll_speed * dt       # avance vers la gauche comme le décor
        if self.x + self.width < 0:       # sortie à gauche : à supprimer
            self.active = False
