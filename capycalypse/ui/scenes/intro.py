# capycalypse/ui/scenes/intro.py
import math
import random

import pygame

from capycalypse import config
from capycalypse.ui.scenes.scene import Scene

LINES = [
    "An 2147. La Russie déclenche une guerre mondiale : l'apocalypse frappe la Terre.",
    "Des missiles pleuvent et une bombe atomique explose près du Pérou.",
    "Chassé par les radiations, un seul être garde son calme : le capybara.",
    "Propulsé par un arc-en-ciel, il fuit vers l'espace pour survivre...",
    "Appuie pour monter. Relâche pour descendre. Survis.",
]

SCROLL_SPEED = 50
LINE_SPACING = 68


class IntroScene(Scene):
    """Scène d'introduction apocalyptique : texte défilant, braises et icônes de touches."""

    def __init__(self, app):
        super().__init__(app)
        self.y = config.HEIGHT
        self.time = 0.0

        self.title_font = pygame.font.Font(None, 76)
        self.font = pygame.font.Font(None, 42)
        self.key_font = pygame.font.Font(None, 26)
        self.hint_font = pygame.font.Font(None, 26)

        self.bg_surface = self._build_apocalypse_background()
        self.embers = self._create_embers(42)

    def _build_apocalypse_background(self):
        """Pré-dessine le ciel apocalyptique en dégradé et la silhouette en ruines."""
        surf = pygame.Surface((config.WIDTH, config.HEIGHT))

        # Dégradé vertical : nuit cendrée -> rouge sombre -> lueur volcanique à l'horizon
        top_color = (16, 8, 18)
        mid_color = (56, 16, 20)
        horizon_color = (128, 42, 18)

        for y in range(config.HEIGHT):
            ratio = y / config.HEIGHT
            if ratio < 0.6:
                t = ratio / 0.6
                c1, c2 = top_color, mid_color
            else:
                t = (ratio - 0.6) / 0.4
                c1, c2 = mid_color, horizon_color
            r = int(c1[0] + (c2[0] - c1[0]) * t)
            g = int(c1[1] + (c2[1] - c1[1]) * t)
            b = int(c1[2] + (c2[2] - c1[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (config.WIDTH, y))

        # Halo de soleil / explosion lointaine à l'horizon
        glow = pygame.Surface((config.WIDTH, config.HEIGHT), pygame.SRCALPHA)
        center = (config.WIDTH // 2, config.HEIGHT - 95)
        for radius, alpha in [(290, 20), (210, 32), (140, 48), (80, 70)]:
            pygame.draw.circle(glow, (255, 110, 30, alpha), center, radius)
        surf.blit(glow, (0, 0))

        # Silhouette de montagnes et ruines en bas de l'écran
        ground_y = config.HEIGHT - 84
        mountains = [
            (0, config.HEIGHT),
            (0, ground_y + 10),
            (110, ground_y - 38),
            (240, ground_y + 2),
            (370, ground_y - 52),
            (510, ground_y - 8),
            (650, ground_y - 26),
            (790, ground_y - 60),
            (940, ground_y - 12),
            (1090, ground_y - 44),
            (1280, ground_y - 6),
            (1280, config.HEIGHT),
        ]
        pygame.draw.polygon(surf, (22, 11, 16), mountains)

        # Quelques silhouettes d'immeubles en ruines
        ruins = [
            (70, ground_y - 55, 42, 70),
            (160, ground_y - 35, 34, 55),
            (430, ground_y - 68, 48, 80),
            (860, ground_y - 50, 38, 65),
            (1020, ground_y - 72, 46, 85),
            (1155, ground_y - 46, 40, 62),
        ]
        for rx, ry, rw, rh in ruins:
            pygame.draw.rect(surf, (15, 7, 11), (rx, ry, rw, rh))
            # Petites fenêtres rougeoyantes
            for wy in range(ry + 10, ry + rh - 14, 16):
                pygame.draw.rect(surf, (210, 78, 26), (rx + 8, wy, 7, 7))
                if rw > 38:
                    pygame.draw.rect(surf, (180, 60, 22), (rx + rw - 16, wy + 3, 7, 7))

        return surf

    def _create_embers(self, count):
        """Crée des particules de braises qui flottent vers le haut."""
        rng = random.Random(2147)
        embers = []
        for _ in range(count):
            embers.append({
                "x": rng.uniform(0, config.WIDTH),
                "y": rng.uniform(0, config.HEIGHT),
                "speed": rng.uniform(22, 68),
                "size": rng.randint(2, 4),
                "phase": rng.uniform(0, math.tau),
                "color": rng.choice([(255, 196, 61), (255, 122, 26), (255, 77, 45)]),
            })
        return embers

    def update(self, dt):
        self.time += dt
        self.y -= SCROLL_SPEED * dt

        for ember in self.embers:
            ember["y"] -= ember["speed"] * dt
            ember["x"] += math.sin(self.time * 2.2 + ember["phase"]) * 18 * dt
            if ember["y"] < -10:
                ember["y"] = config.HEIGHT + 10

        if self.y < -len(LINES) * LINE_SPACING:
            self.start_game()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.start_game()

    def start_game(self):
        from capycalypse.ui.scenes.play import PlayScene

        self.app.intro_seen = True
        self.app.change_scene(PlayScene(self.app))

    def _draw_text_with_shadow(self, screen, font, text, color, center, alpha=255):
        """Dessine un texte centré avec ombre portée et opacité contrôlée."""
        if alpha <= 0:
            return
        shadow = font.render(text, True, (10, 4, 8))
        main = font.render(text, True, color)
        if alpha < 255:
            shadow.set_alpha(alpha)
            main.set_alpha(alpha)
        rect = main.get_rect(center=center)
        screen.blit(shadow, (rect.x + 2, rect.y + 3))
        screen.blit(main, rect)

    def _draw_keycap(self, screen, label, x, y, width=None, highlight=False):
        """Dessine une touche de clavier stylisée (keycap) et retourne sa largeur."""
        text_surf = self.key_font.render(label, True, (255, 240, 224))
        w = width if width is not None else max(46, text_surf.get_width() + 26)
        h = 34

        # Base / relief 3D de la touche
        border_color = (255, 145, 48) if highlight else (180, 95, 60)
        bg_color = (58, 26, 22) if highlight else (38, 20, 22)

        pygame.draw.rect(screen, (14, 6, 9), (x, y + 3, w, h), border_radius=7)
        pygame.draw.rect(screen, bg_color, (x, y, w, h), border_radius=7)
        pygame.draw.rect(screen, border_color, (x, y, w, h), width=2, border_radius=7)
        screen.blit(text_surf, text_surf.get_rect(center=(x + w // 2, y + h // 2)))
        return w

    def _draw_mouse_icon(self, screen, x, y):
        """Dessine une icône de souris avec le bouton gauche mis en avant."""
        w, h = 24, 34
        # Corps de la souris
        pygame.draw.rect(screen, (38, 20, 22), (x, y, w, h), border_radius=11)
        # Bouton gauche allumé en orange
        pygame.draw.rect(screen, (255, 122, 26), (x + 2, y + 2, w // 2 - 2, h // 2 - 3), border_top_left_radius=9)
        # Contour et séparateurs
        pygame.draw.rect(screen, (220, 130, 80), (x, y, w, h), width=2, border_radius=11)
        pygame.draw.line(screen, (220, 130, 80), (x + w // 2, y + 2), (x + w // 2, y + h // 2), 1)
        pygame.draw.line(screen, (220, 130, 80), (x + 2, y + h // 2), (x + w - 2, y + h // 2), 1)
        return w

    def _draw_controls_bar(self, screen):
        """Dessine le bandeau inférieur avec les icônes de touches et la barre de progression."""
        bar_h = 74
        bar_y = config.HEIGHT - bar_h

        # Fond semi-transparent sombre
        bar = pygame.Surface((config.WIDTH, bar_h), pygame.SRCALPHA)
        bar.fill((14, 7, 12, 215))
        pygame.draw.line(bar, (255, 122, 26, 170), (0, 0), (config.WIDTH, 0), 2)
        screen.blit(bar, (0, bar_y))

        # Barre de progression fine en haut du bandeau
        total_scroll = config.HEIGHT + len(LINES) * LINE_SPACING
        progress = max(0.0, min(1.0, (config.HEIGHT - self.y) / total_scroll))
        pygame.draw.rect(screen, (255, 122, 26), (0, bar_y, int(config.WIDTH * progress), 3))

        # Côté gauche : contrôles en jeu (ESPACE + Clic gauche)
        cy = bar_y + 20
        x = 36
        w_space = self._draw_keycap(screen, "ESPACE", x, cy, width=102)
        x += w_space + 10

        plus = self.hint_font.render("ou", True, (185, 155, 145))
        screen.blit(plus, (x, cy + 8))
        x += plus.get_width() + 10

        w_mouse = self._draw_mouse_icon(screen, x, cy)
        x += w_mouse + 12

        move_txt = self.hint_font.render("Maintenir : Voler (monter)", True, (238, 224, 212))
        screen.blit(move_txt, (x, cy + 8))

        # Côté droit : passer l'intro avec légère pulsation sur la touche ESPACE
        pulse = (math.sin(self.time * 4.5) + 1) / 2 > 0.35
        skip_txt = self.hint_font.render("Passer l'intro", True, (255, 210, 140))
        skip_w = 102 + 12 + skip_txt.get_width()
        rx = config.WIDTH - 36 - skip_w

        w_skip = self._draw_keycap(screen, "ESPACE", rx, cy, width=102, highlight=pulse)
        screen.blit(skip_txt, (rx + w_skip + 12, cy + 8))

    def draw(self, screen):
        # 1. Fond apocalyptique
        screen.blit(self.bg_surface, (0, 0))

        # 2. Braises flottantes
        for ember in self.embers:
            pygame.draw.circle(screen, ember["color"], (int(ember["x"]), int(ember["y"])), ember["size"])

        # 3. Titre "CAPYCALYPSE" qui défile juste au-dessus des lignes
        title_y = self.y - 84
        if -80 < title_y < config.HEIGHT - 40:
            self._draw_text_with_shadow(
                screen, self.title_font, "CAPYCALYPSE", (255, 140, 42), (config.WIDTH // 2, title_y)
            )
            line_w = 240
            pygame.draw.line(
                screen,
                (255, 122, 26),
                (config.WIDTH // 2 - line_w // 2, title_y + 34),
                (config.WIDTH // 2 + line_w // 2, title_y + 34),
                2,
            )

        # 4. Lignes de l'histoire avec fondu en haut et près du bandeau du bas
        for i, line in enumerate(LINES):
            line_y = self.y + i * LINE_SPACING
            if line_y < -40 or line_y > config.HEIGHT - 60:
                continue

            alpha = 255
            if line_y < 110:
                alpha = max(0, int(255 * (line_y / 110)))
            elif line_y > config.HEIGHT - 160:
                alpha = max(0, int(255 * ((config.HEIGHT - 70 - line_y) / 90)))

            color = (255, 214, 102) if i == len(LINES) - 1 else (244, 232, 222)
            self._draw_text_with_shadow(screen, self.font, line, color, (config.WIDTH // 2, line_y), alpha=alpha)

        # 5. Bandeau inférieur avec icônes de touches et progression
        self._draw_controls_bar(screen)
