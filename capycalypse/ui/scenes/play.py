import pygame

from capycalypse.logic.world import World
from capycalypse.ui.background import ScrollingBackground, make_placeholder_background
from capycalypse.ui.scenes.scene import Scene
from capycalypse.logic.obstacles import AtomicBomb, Bird, Laser, LaserDrone, Meteor, Missile
from capycalypse.logic.spawner import Spawner
from capycalypse.ui.hud import Hud  # Import du HUD (affiche le score pendant la partie et nombre de pièces)

class PlayScene(Scene):
    """Scène de jeu : relie le monde (logique) au clavier et à l'écran."""

    def __init__(self, app):
        super().__init__(app)
        self.world = World()                                                     # Tout l'état de la partie (T13)
        self.background = ScrollingBackground(make_placeholder_background())     # Fond qui défile (T14)
        self.hud = Hud()                                                         # Le score affiché pendant la partie et nombre de pièces

    def update(self, dt):
        # 1. Lire les touches : get_pressed() est vrai tant que la touche est enfoncée.
        keys = pygame.key.get_pressed()
        mouse_down = pygame.mouse.get_pressed()[0]                         # [0] = clic gauche
        self.world.player.thrusting = keys[pygame.K_SPACE] or mouse_down   # ESPACE ou clic = poussée

        # 2. Faire avancer toute la partie (joueur, obstacles, distance), puis le fond.
        self.world.update(dt)
        self.background.update(dt, self.world.speed)                       # Le fond suit la vitesse du jeu
        
        # Vérifier si game over
        if self.world.game_over == True:
            # Importer la scene Game Over
            from capycalypse.ui.scenes.game_over import GameOverScene
            # Changer de scene en GameOverScene
            self.app.change_scene(GameOverScene(self.app, self.world))

    def draw(self, screen):
        self.background.draw(screen)                                       # D'abord le fond (derrière)

        # Les pièces : des ronds jaunes pour l'instant (vrais graphismes en T30)
        for coin in self.world.coins:
            pygame.draw.ellipse(screen, (255, 210, 63), (coin.x, coin.y, coin.width, coin.height))

        p = self.world.player
        # Pour l'instant, le capybara est un simple rectangle marron.
        pygame.draw.rect(screen, (160, 103, 58), (p.x, p.y, p.width, p.height))   # Puis le capybara (devant)

        obstacles = self.world.obstacles
        for obstacle in obstacles:
            if(type(obstacle) == Bird):
                pygame.draw.rect(screen, (0, 0, 255), (obstacle.x, obstacle.y, obstacle.width, obstacle.height))
            if(type(obstacle) == Missile):
                pygame.draw.rect(screen, (255, 0, 0), (obstacle.x, obstacle.y, obstacle.width, obstacle.height))
            # Rectangles de couleur provisoires, en attendant les images (T28)
            if(type(obstacle) == Meteor):
                pygame.draw.rect(screen, (255, 230, 0), (obstacle.x, obstacle.y, obstacle.width, obstacle.height))
            if(type(obstacle) == AtomicBomb):
                pygame.draw.rect(screen, (60, 200, 60), (obstacle.x, obstacle.y, obstacle.width, obstacle.height))
            if(type(obstacle) == Laser):
                if obstacle.is_warning():
                    # Avertissement : contour blanc de la zone du rayon, toujours visible (largeur de trait 2 px)
                    pygame.draw.rect(screen, (255, 255, 255), (obstacle.x, obstacle.y, obstacle.width, obstacle.height), 2)
                else:
                    pygame.draw.rect(screen, (255, 0, 80), (obstacle.x, obstacle.y, obstacle.width, obstacle.height))
            if(type(obstacle) == LaserDrone):
                # Visée : contour blanc des rayons (trait de 2 px), affiché tant qu'il ne tire pas
                if obstacle.is_aiming():
                    for beam in obstacle.beam_rects():
                        pygame.draw.rect(screen, (255, 255, 255), beam, 2)
                # Tir : les 2 rayons rouges (exactement les rectangles de collision)
                if obstacle.is_firing():
                    for beam in obstacle.beam_rects():
                        pygame.draw.rect(screen, (255, 0, 80), beam)
                pygame.draw.rect(screen, (150, 150, 170), (obstacle.x, obstacle.y, obstacle.width, obstacle.height))
                # Base au sol, toujours affichée : même rectangle gris que le drone
                pygame.draw.rect(screen, (150, 150, 170), obstacle.base_rect())
        # Dessiner le Hud (score affiché pendant la partie)
        self.hud.draw(screen, self.world)
    
    def stop(self):
        # TODO : A revoir car pas arret sur image mais création du début de la scène de test
        self.background = ScrollingBackground(make_placeholder_background(), speed_factor=0)