# capycalypse/ui/theme.py
"""Palette et composants visuels partagés par les menus, l'écran de fin et la pause."""
import pygame

# Palette cohérente avec l'ambiance apocalyptique pixel art de Capycalypse
ORANGE = (255, 122, 26)
GOLD = (255, 210, 63)
RED = (235, 56, 56)
CREAM = (248, 236, 224)
MUTED = (186, 174, 178)
DARK_BG = (18, 12, 18)
PANEL_BG = (24, 16, 24)
SHADOW = (10, 6, 10)


def draw_text_shadow(screen, font, text, color, center, offset=(2, 3)):
    """Dessine un texte centré avec ombre portée nette pour rester lisible sur tout décor."""
    shadow = font.render(text, True, SHADOW)
    front = font.render(text, True, color)
    rect = front.get_rect(center=center)
    screen.blit(shadow, (rect.x + offset[0], rect.y + offset[1]))
    screen.blit(front, rect)
    return rect


def draw_panel(screen, rect, border_color=ORANGE, bg_alpha=215):
    """Dessine un panneau sombre translucide avec ombre, bordure colorée et liseré supérieur."""
    x, y, w, h = rect

    # Ombre portée douce sous le panneau
    shadow = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (6, 4, 8, 150), (0, 0, w, h), border_radius=14)
    screen.blit(shadow, (x + 4, y + 6))

    # Corps du panneau semi-transparent
    panel = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(panel, (*PANEL_BG, bg_alpha), (0, 0, w, h), border_radius=14)
    # Fine barre d'accent en haut du panneau
    pygame.draw.rect(panel, (*border_color, 210), (16, 0, w - 32, 4), border_radius=2)
    pygame.draw.rect(panel, (*border_color, 220), (0, 0, w, h), width=2, border_radius=14)
    screen.blit(panel, (x, y))


def draw_button(screen, font, label, rect, selected=False, accent=GOLD):
    """Dessine un bouton arcade encadré ; mis en valeur avec bordure dorée quand sélectionné."""
    x, y, w, h = rect

    # Relief 3D sous le bouton
    pygame.draw.rect(screen, SHADOW, (x, y + 4, w, h), border_radius=10)

    if selected:
        bg_color = (64, 34, 24)
        border_color = accent
        text_color = accent
    else:
        bg_color = (36, 24, 32)
        border_color = (118, 76, 68)
        text_color = CREAM

    pygame.draw.rect(screen, bg_color, (x, y, w, h), border_radius=10)
    pygame.draw.rect(screen, border_color, (x, y, w, h), width=3 if selected else 2, border_radius=10)

    # Reflet discret et flèches dessinées (évite les glyphes Unicode absents de la police par défaut)
    if selected:
        pygame.draw.line(screen, (255, 232, 140), (x + 12, y + 3), (x + w - 12, y + 3), 2)
        cy = y + h // 2
        # Flèche gauche (pointe vers la droite)
        pygame.draw.polygon(screen, accent, [(x + 18, cy - 7), (x + 18, cy + 7), (x + 28, cy)])
        # Flèche droite (pointe vers la gauche)
        pygame.draw.polygon(screen, accent, [(x + w - 18, cy - 7), (x + w - 18, cy + 7), (x + w - 28, cy)])

    draw_text_shadow(screen, font, label, text_color, (x + w // 2, y + h // 2), offset=(2, 2))


def draw_keycap(screen, font, label, x, y):
    """Dessine une petite touche clavier stylisée et retourne sa largeur."""
    text_surf = font.render(label, True, CREAM)
    w = max(36, text_surf.get_width() + 20)
    h = 28
    pygame.draw.rect(screen, SHADOW, (x, y + 2, w, h), border_radius=6)
    pygame.draw.rect(screen, (42, 24, 28), (x, y, w, h), border_radius=6)
    pygame.draw.rect(screen, (186, 102, 58), (x, y, w, h), width=2, border_radius=6)
    screen.blit(text_surf, text_surf.get_rect(center=(x + w // 2, y + h // 2)))
    return w


def draw_hints_bar(screen, font, hints):
    """Dessine le bandeau inférieur d'aides clavier (liste de tuples (touche, texte))."""
    bar_h = 52
    bar_y = screen.get_height() - bar_h

    bar = pygame.Surface((screen.get_width(), bar_h), pygame.SRCALPHA)
    bar.fill((14, 8, 14, 205))
    pygame.draw.line(bar, (*ORANGE, 160), (0, 0), (screen.get_width(), 0), 2)
    screen.blit(bar, (0, bar_y))

    # Calcule la largeur totale pour centrer proprement toutes les aides
    gap = 28
    items = []
    total_w = 0
    for key_label, desc in hints:
        key_w = max(36, font.size(key_label)[0] + 20)
        desc_surf = font.render(desc, True, MUTED)
        item_w = key_w + 8 + desc_surf.get_width()
        items.append((key_label, desc_surf, item_w))
        total_w += item_w
    total_w += gap * max(0, len(items) - 1)

    x = (screen.get_width() - total_w) // 2
    y = bar_y + (bar_h - 28) // 2
    for key_label, desc_surf, _ in items:
        kw = draw_keycap(screen, font, key_label, x, y)
        screen.blit(desc_surf, (x + kw + 8, y + 5))
        x += kw + 8 + desc_surf.get_width() + gap
