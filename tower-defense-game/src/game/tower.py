import math

import pygame

from game.graphics import draw_shadow
from settings import STONE_COLOR, VALID_PLACEMENT_COLOR, INVALID_PLACEMENT_COLOR
from utils.helpers import darken, lighten

BARREL_COLOR = (48, 48, 56)
MUZZLE_FLASH_COLOR = (255, 240, 170)


class Tower:
    """Torre base: busca al enemigo más adelantado dentro de su alcance, lo apunta y le dispara."""

    # Valores por defecto; cada tipo de torre los sobrescribe
    NAME = "Torre"
    DAMAGE = 10
    RANGE = 120
    COST = 50
    FIRE_RATE = 1.0   # disparos por segundo
    RADIUS = 15
    COLOR = (255, 255, 0)

    # Aspecto del cañón
    BARREL_LENGTH = 18
    BARREL_WIDTH = 6
    BARRELS = 1
    TRACER_WIDTH = 2

    SHOT_DURATION = 0.08  # segundos que se ve el disparo

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.damage = self.DAMAGE
        self.range = self.RANGE
        self.cost = self.COST
        self.fire_rate = self.FIRE_RATE
        self.radius = self.RADIUS
        self.color = self.COLOR
        self.cooldown = 0.0
        self.angle = -math.pi / 2   # al construirse apunta hacia arriba
        self.last_shot = None       # (x, y) del último objetivo, para dibujar el disparo
        self.shot_timer = 0.0

    # ------------------------------------------------------------------
    # Lógica
    # ------------------------------------------------------------------
    def is_in_range(self, enemy):
        dx = self.x - enemy.x
        dy = self.y - enemy.y
        distance = (dx ** 2 + dy ** 2) ** 0.5
        return distance <= self.range

    def find_target(self, enemies):
        """Elige al enemigo vivo y en alcance que más ha avanzado por el camino."""
        candidates = [e for e in enemies if not e.is_dead() and self.is_in_range(e)]
        if not candidates:
            return None
        return max(candidates, key=lambda e: e.distance_traveled)

    def attack(self, enemy):
        """Dispara a un enemigo. Devuelve True si lo mata."""
        if self.is_in_range(enemy):
            self.last_shot = (enemy.x, enemy.y)
            self.shot_timer = self.SHOT_DURATION
            return enemy.take_damage(self.damage)
        return False

    def update(self, dt, enemies):
        """Apunta, recarga y dispara si puede. Devuelve el enemigo alcanzado o None."""
        self.cooldown = max(0.0, self.cooldown - dt)
        self.shot_timer = max(0.0, self.shot_timer - dt)
        target = self.find_target(enemies)
        if target is None:
            return None
        self.angle = math.atan2(target.y - self.y, target.x - self.x)
        if self.cooldown > 0:
            return None
        self.cooldown = 1 / self.fire_rate
        self.attack(target)
        return target

    def muzzle_position(self):
        return (
            self.x + math.cos(self.angle) * self.BARREL_LENGTH,
            self.y + math.sin(self.angle) * self.BARREL_LENGTH,
        )

    # ------------------------------------------------------------------
    # Dibujo
    # ------------------------------------------------------------------
    def draw(self, pantalla, show_range=False):
        if show_range:
            self.draw_range(pantalla, self.x, self.y, self.color)
        self.draw_body(pantalla, self.x, self.y, self.angle)

    def draw_shot(self, pantalla):
        """Trazo del disparo y fogonazo en la boca del cañón (se pinta encima de los enemigos)."""
        if self.shot_timer <= 0 or not self.last_shot:
            return
        ratio = self.shot_timer / self.SHOT_DURATION
        tip = self.muzzle_position()
        target = (int(self.last_shot[0]), int(self.last_shot[1]))
        pygame.draw.line(pantalla, lighten(self.color, 0.55), tip, target, self.TRACER_WIDTH)
        pygame.draw.circle(pantalla, MUZZLE_FLASH_COLOR, tip, self.BARREL_WIDTH * 0.6 + 3 * ratio)

    @classmethod
    def draw_range(cls, pantalla, x, y, color, alpha=40):
        overlay = pygame.Surface((cls.RANGE * 2, cls.RANGE * 2), pygame.SRCALPHA)
        pygame.draw.circle(overlay, (*color, alpha), (cls.RANGE, cls.RANGE), cls.RANGE)
        pygame.draw.circle(overlay, (*color, 160), (cls.RANGE, cls.RANGE), cls.RANGE, 2)
        pantalla.blit(overlay, (int(x) - cls.RANGE, int(y) - cls.RANGE))

    @classmethod
    def draw_body(cls, pantalla, x, y, angle=-math.pi / 2, scale=1.0, shadow=True):
        """Base de piedra octogonal + torreta de color + cañón(es) apuntando a 'angle'."""
        r = cls.RADIUS * scale
        if shadow:
            draw_shadow(pantalla, x, y, r)
        # Base octogonal (cabe dentro del radio, así no pisa a otras torres)
        base = [
            (x + math.cos(math.pi / 8 + i * math.pi / 4) * r, y + math.sin(math.pi / 8 + i * math.pi / 4) * r)
            for i in range(8)
        ]
        inner = [(x + (px - x) * 0.78, y + (py - y) * 0.78) for px, py in base]
        pygame.draw.polygon(pantalla, darken(STONE_COLOR, 0.4), base)
        pygame.draw.polygon(pantalla, STONE_COLOR, inner)

        # Cañones: se dibujan antes que la torreta para que salgan "de dentro"
        dx, dy = math.cos(angle), math.sin(angle)
        px, py = -dy, dx
        length, width = cls.BARREL_LENGTH * scale, cls.BARREL_WIDTH * scale
        spacing = width * 0.75 if cls.BARRELS > 1 else 0
        for i in range(cls.BARRELS):
            offset = (i - (cls.BARRELS - 1) / 2) * 2 * spacing
            cx, cy = x + px * offset, y + py * offset
            hw = width / 2
            barrel = [
                (cx + px * hw, cy + py * hw),
                (cx + dx * length + px * hw, cy + dy * length + py * hw),
                (cx + dx * length - px * hw, cy + dy * length - py * hw),
                (cx - px * hw, cy - py * hw),
            ]
            pygame.draw.polygon(pantalla, BARREL_COLOR, barrel)
            pygame.draw.polygon(pantalla, (20, 20, 24), barrel, 1)

        # Torreta
        turret = r * 0.58
        pygame.draw.circle(pantalla, darken(cls.COLOR, 0.45), (x, y), turret)
        pygame.draw.circle(pantalla, cls.COLOR, (x, y), turret - max(1.5, 2 * scale))
        pygame.draw.circle(pantalla, lighten(cls.COLOR, 0.55), (x - turret * 0.3, y - turret * 0.3), turret * 0.3)

    @classmethod
    def draw_preview(cls, pantalla, x, y, valid):
        """Fantasma semitransparente bajo el ratón: verde si se puede construir, rojo si no."""
        color = VALID_PLACEMENT_COLOR if valid else INVALID_PLACEMENT_COLOR
        cls.draw_range(pantalla, x, y, color, alpha=45)
        size = int((cls.RADIUS + cls.BARREL_LENGTH) * 2 + 4)
        ghost = pygame.Surface((size, size), pygame.SRCALPHA)
        cls.draw_body(ghost, size / 2, size / 2, shadow=False)
        ghost.set_alpha(170)
        pantalla.blit(ghost, (int(x - size / 2), int(y - size / 2)))


class BasicTower(Tower):
    """Torre básica: amarilla, equilibrada y barata."""
    NAME = "Básica"
    DAMAGE = 10
    RANGE = 120
    COST = 50
    FIRE_RATE = 1.0
    RADIUS = 15
    COLOR = (255, 255, 0)
    BARREL_LENGTH = 18
    BARREL_WIDTH = 6


class HeavyTower(Tower):
    """Torre pesada: gris, mucho daño y alcance pero dispara despacio."""
    NAME = "Pesada"
    DAMAGE = 40
    RANGE = 160
    COST = 120
    FIRE_RATE = 0.5
    RADIUS = 20
    COLOR = (150, 150, 160)
    BARREL_LENGTH = 25
    BARREL_WIDTH = 10
    TRACER_WIDTH = 4


class FastTower(Tower):
    """Torre rápida: naranja, poco daño pero ráfagas muy seguidas con doble cañón."""
    NAME = "Rápida"
    DAMAGE = 4
    RANGE = 100
    COST = 70
    FIRE_RATE = 4.0
    RADIUS = 12
    COLOR = (255, 165, 0)
    BARREL_LENGTH = 16
    BARREL_WIDTH = 4
    BARRELS = 2
    TRACER_WIDTH = 1
