"""Dibujo procedural (sin imágenes): terreno, decorados, iconos y paneles."""
import random
from functools import lru_cache

import pygame

from settings import (
    MAP_WIDTH,
    MAP_HEIGHT,
    PATH,
    PATH_WIDTH,
    BACKGROUND_COLOR,
    PATH_COLOR,
    PATH_EDGE_COLOR,
    PANEL_TOP_COLOR,
    PANEL_BOTTOM_COLOR,
    STONE_COLOR,
    MONEY_COLOR,
)
from utils.helpers import blend, darken, lighten


# ----------------------------------------------------------------------
# Terreno (se dibuja una sola vez al empezar y se reutiliza cada fotograma)
# ----------------------------------------------------------------------
def render_background(seed=7):
    rng = random.Random(seed)  # semilla fija: el mapa siempre se ve igual
    surface = pygame.Surface((MAP_WIDTH, MAP_HEIGHT))
    surface.fill(BACKGROUND_COLOR)
    _draw_grass(surface, rng)
    _draw_decor(surface, rng)
    _draw_path(surface, PATH_EDGE_COLOR, PATH_WIDTH + 8)
    _draw_path(surface, PATH_COLOR, PATH_WIDTH)
    _draw_pebbles(surface, rng)
    return surface


def render_foreground():
    """Portal de entrada y castillo de la meta: se pintan ENCIMA de los enemigos."""
    surface = pygame.Surface((MAP_WIDTH, MAP_HEIGHT), pygame.SRCALPHA)
    _draw_portal(surface, *PATH[0])
    _draw_castle(surface, *PATH[-1])
    return surface


def castle_rect():
    """Hueco del castillo de la meta: entero dentro del mapa, los enemigos 'entran' por la puerta."""
    size = 64
    x, y = PATH[-1]
    return pygame.Rect(min(x, MAP_WIDTH) - size - 4, y - size // 2, size, size)


def _draw_grass(surface, rng):
    # Manchas suaves de distinto tono para romper el color plano
    patches = pygame.Surface((MAP_WIDTH, MAP_HEIGHT), pygame.SRCALPHA)
    for _ in range(90):
        tone = (255, 255, 200) if rng.random() < 0.5 else (0, 40, 0)
        center = (rng.randrange(MAP_WIDTH), rng.randrange(MAP_HEIGHT))
        radius = rng.randint(25, 70)
        # Varios círculos concéntricos muy transparentes = borde difuminado
        layer = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for step in range(5):
            pygame.draw.circle(layer, (*tone, 3), (radius, radius), radius * (1 - step * 0.18))
        patches.blit(layer, (center[0] - radius, center[1] - radius))
    surface.blit(patches, (0, 0))

    # Matas de hierba: grupos de 3 briznas
    dark, light = darken(BACKGROUND_COLOR, 0.25), lighten(BACKGROUND_COLOR, 0.18)
    for _ in range(650):
        x, y = rng.randrange(MAP_WIDTH), rng.randrange(MAP_HEIGHT)
        color = dark if rng.random() < 0.6 else light
        for offset in (-2, 0, 2):
            tip = (x + offset + rng.randint(-1, 1), y - rng.randint(3, 6))
            pygame.draw.line(surface, color, (x + offset, y), tip)


def _draw_decor(surface, rng):
    # Flores
    for _ in range(45):
        x, y = rng.randrange(MAP_WIDTH), rng.randrange(MAP_HEIGHT)
        petal = rng.choice([(250, 250, 250), (250, 220, 90), (240, 150, 190)])
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            pygame.draw.circle(surface, petal, (x + dx, y + dy), 2)
        pygame.draw.circle(surface, (240, 180, 40), (x, y), 1)
    # Piedras
    for _ in range(14):
        x, y = rng.randrange(MAP_WIDTH), rng.randrange(MAP_HEIGHT)
        w, h = rng.randint(8, 16), rng.randint(6, 11)
        rect = pygame.Rect(x, y, w, h)
        pygame.draw.ellipse(surface, darken(BACKGROUND_COLOR, 0.35), rect.move(1, 2))
        pygame.draw.ellipse(surface, (128, 128, 120), rect)
        pygame.draw.ellipse(surface, (165, 165, 155), rect.inflate(-w // 2, -h // 2).move(-1, -1))


def _draw_path(surface, color, width):
    pygame.draw.lines(surface, color, False, PATH, width)
    for point in PATH[1:-1]:  # redondea las esquinas
        pygame.draw.circle(surface, color, point, width // 2)


def _draw_pebbles(surface, rng):
    margin = PATH_WIDTH / 2 - 4
    for _ in range(420):
        i = rng.randrange(len(PATH) - 1)
        (ax, ay), (bx, by) = PATH[i], PATH[i + 1]
        t = rng.random()
        length = max(abs(bx - ax), abs(by - ay))
        # Desplazamiento perpendicular al tramo (los tramos son horizontales o verticales)
        nx, ny = ((by - ay) / length, (ax - bx) / length) if length else (0, 0)
        offset = rng.uniform(-margin, margin)
        x = ax + (bx - ax) * t + nx * offset
        y = ay + (by - ay) * t + ny * offset
        color = darken(PATH_COLOR, 0.18) if rng.random() < 0.6 else lighten(PATH_COLOR, 0.2)
        pygame.draw.circle(surface, color, (int(x), int(y)), rng.choice((1, 1, 2)))


def _draw_portal(surface, x, y):
    for i, color in enumerate([(70, 30, 110), (120, 60, 190), (60, 20, 90), (20, 5, 35)]):
        inset = i * 5
        rect = pygame.Rect(x - 22 + inset, y - 32 + inset, 44 - 2 * inset, 64 - 2 * inset)
        pygame.draw.ellipse(surface, color, rect)


def _draw_castle(surface, x, y):
    rect = castle_rect()
    pygame.draw.rect(surface, (0, 0, 0, 70), rect.move(4, 5), border_radius=4)   # sombra
    pygame.draw.rect(surface, darken(STONE_COLOR, 0.35), rect, border_radius=4)
    pygame.draw.rect(surface, STONE_COLOR, rect.inflate(-6, -6), border_radius=3)
    pygame.draw.rect(surface, darken(STONE_COLOR, 0.2), rect.inflate(-22, -22))  # patio
    # Almenas alrededor del muro
    for i in range(4):
        step = 6 + i * 15
        for merlon in (
            (rect.x + step, rect.y + 3), (rect.x + step, rect.bottom - 9),
            (rect.x + 3, rect.y + step), (rect.right - 9, rect.y + step),
        ):
            pygame.draw.rect(surface, lighten(STONE_COLOR, 0.25), (*merlon, 6, 6))
    # Puerta mirando al camino
    pygame.draw.rect(surface, (70, 42, 22), (rect.x - 2, y - 13, 8, 26), border_radius=3)
    # Bandera
    pygame.draw.line(surface, (60, 40, 30), rect.center, (rect.centerx, rect.centery - 20), 2)
    pygame.draw.polygon(surface, (215, 40, 40), [
        (rect.centerx, rect.centery - 20), (rect.centerx + 14, rect.centery - 15), (rect.centerx, rect.centery - 10),
    ])


# ----------------------------------------------------------------------
# Piezas reutilizables
# ----------------------------------------------------------------------
@lru_cache(maxsize=None)
def shadow_surface(radius):
    """Sombra elíptica semitransparente para colocar bajo torres y enemigos."""
    w, h = int(radius * 2.2), int(radius * 1.1)
    surface = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(surface, (0, 0, 0, 75), surface.get_rect())
    return surface


def draw_shadow(surface, x, y, radius):
    shadow = shadow_surface(int(radius))
    surface.blit(shadow, (int(x - shadow.get_width() / 2), int(y + radius * 0.45 - shadow.get_height() / 2)))


def render_panel(width, height):
    surface = pygame.Surface((width, height))
    for y in range(height):
        color = blend(PANEL_TOP_COLOR, PANEL_BOTTOM_COLOR, y / max(height - 1, 1))
        pygame.draw.line(surface, color, (0, y), (width, y))
    pygame.draw.line(surface, (95, 95, 112), (0, 0), (width, 0), 2)
    return surface


def draw_pill(surface, rect, alpha=140, radius=12, color=(0, 0, 0)):
    """Rectángulo redondeado semitransparente (fondo de avisos y textos)."""
    overlay = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(overlay, (*color, alpha), overlay.get_rect(), border_radius=radius)
    surface.blit(overlay, rect.topleft)


def draw_heart(surface, x, y, size=16, color=(230, 60, 70)):
    r = size // 4
    pygame.draw.circle(surface, color, (x - r, y - r // 2), r + 1)
    pygame.draw.circle(surface, color, (x + r, y - r // 2), r + 1)
    pygame.draw.polygon(surface, color, [(x - 2 * r - 1, y), (x + 2 * r + 1, y), (x, y + 2 * r)])
    pygame.draw.circle(surface, lighten(color, 0.5), (x - r - 1, y - r // 2 - 1), max(1, r // 2))


def draw_coin(surface, x, y, radius=8):
    pygame.draw.circle(surface, darken(MONEY_COLOR, 0.4), (x, y + 1), radius)
    pygame.draw.circle(surface, MONEY_COLOR, (x, y), radius)
    pygame.draw.circle(surface, darken(MONEY_COLOR, 0.2), (x, y), radius - 3, 1)
    pygame.draw.circle(surface, lighten(MONEY_COLOR, 0.6), (x - radius // 3, y - radius // 3), max(1, radius // 4))


def draw_flag(surface, x, y, color=(90, 170, 250)):
    pygame.draw.line(surface, (200, 200, 200), (x - 5, y + 8), (x - 5, y - 8), 2)
    pygame.draw.polygon(surface, color, [(x - 4, y - 8), (x + 7, y - 4), (x - 4, y)])


def draw_enemy_icon(surface, x, y, color=(230, 60, 60)):
    pygame.draw.circle(surface, darken(color, 0.4), (x, y), 8)
    pygame.draw.circle(surface, color, (x, y), 7)
    for dx in (-3, 3):
        pygame.draw.circle(surface, (255, 255, 255), (x + dx, y - 1), 2)
        pygame.draw.circle(surface, (0, 0, 0), (x + dx, y - 1), 1)
