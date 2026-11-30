"""Efectos visuales: partículas, textos flotantes y destello rojo al perder vida."""
import math
import random

import pygame

from utils.helpers import lighten


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color", "size")

    def __init__(self, x, y, vx, vy, life, color, size):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.life = self.max_life = life
        self.color = color
        self.size = size


class FloatingText:
    __slots__ = ("text", "x", "y", "color", "life", "max_life")

    def __init__(self, text, x, y, color, life=0.9):
        self.text, self.x, self.y, self.color = text, x, y, color
        self.life = self.max_life = life


class Effects:
    FLASH_DURATION = 0.45

    def __init__(self, map_size):
        self.vignette = _render_vignette(map_size)
        self.clear()

    def clear(self):
        self.particles = []
        self.texts = []
        self.flash = 0.0

    # --- Crear efectos ---
    def burst(self, x, y, color, count=14, speed=(40, 160), size=(2, 5), life=(0.35, 0.7)):
        """Explosión de partículas (al morir un enemigo)."""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            v = random.uniform(*speed)
            self.particles.append(Particle(
                x, y, math.cos(angle) * v, math.sin(angle) * v,
                random.uniform(*life), color, random.uniform(*size),
            ))

    def sparks(self, x, y, color, count=4):
        """Chispas pequeñas donde impacta un disparo."""
        self.burst(x, y, lighten(color, 0.5), count=count, speed=(30, 100), size=(1, 2.5), life=(0.1, 0.25))

    def floating_text(self, text, x, y, color):
        self.texts.append(FloatingText(text, x, y, color))

    def damage_flash(self):
        self.flash = self.FLASH_DURATION

    # --- Actualizar y dibujar ---
    def update(self, dt):
        drag = max(0.0, 1 - 4 * dt)  # las partículas frenan poco a poco
        for p in self.particles:
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vx *= drag
            p.vy *= drag
            p.life -= dt
        self.particles = [p for p in self.particles if p.life > 0]
        for t in self.texts:
            t.y -= 35 * dt
            t.life -= dt
        self.texts = [t for t in self.texts if t.life > 0]
        self.flash = max(0.0, self.flash - dt)

    def draw(self, surface, font):
        for p in self.particles:
            radius = max(1, p.size * p.life / p.max_life)
            pygame.draw.circle(surface, p.color, (p.x, p.y), radius)
        for t in self.texts:
            alpha = int(255 * min(1, t.life / (t.max_life * 0.5)))  # se desvanece en la segunda mitad
            for color, offset in (((0, 0, 0), 2), (t.color, 0)):
                text = font.render(t.text, True, color)
                text.set_alpha(alpha)
                rect = text.get_rect(center=(int(t.x) + offset, int(t.y) + offset))
                surface.blit(text, rect)

    def draw_flash(self, surface):
        if self.flash > 0:
            self.vignette.set_alpha(int(255 * self.flash / self.FLASH_DURATION))
            surface.blit(self.vignette, (0, 0))


def _render_vignette(size):
    """Marco rojo que se difumina hacia el centro."""
    w, h = size
    surface = pygame.Surface(size, pygame.SRCALPHA)
    band = 70
    for i in range(band):
        alpha = int(170 * (1 - i / band) ** 2)
        pygame.draw.rect(surface, (220, 30, 30, alpha), (i, i, w - 2 * i, h - 2 * i), 1)
    return surface
