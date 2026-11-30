import pygame

from game.graphics import draw_shadow
from settings import PATH_COLOR
from utils.helpers import blend, darken, lighten

WHITE = (255, 255, 255)


class Enemy:
    """Enemigo base: recorre el camino y, si llega al final, quita vida al jugador."""

    # Valores por defecto; cada tipo de enemigo los sobrescribe
    BASE_HEALTH = 30
    SPEED = 80       # píxeles por segundo
    DAMAGE = 5       # vida que quita al jugador si llega al final
    REWARD = 10      # dinero que da al morir
    RADIUS = 10
    COLOR = (255, 0, 0)

    HIT_FLASH = 0.08  # segundos que se ilumina al recibir un disparo

    def __init__(self, path, health_multiplier=1.0):
        self.path = path
        self.x, self.y = path[0]
        self.next_point = 1
        self.max_health = round(self.BASE_HEALTH * health_multiplier)
        self.health = self.max_health
        self.speed = self.SPEED
        self.damage = self.DAMAGE
        self.reward = self.REWARD
        self.radius = self.RADIUS
        self.color = self.COLOR
        self.distance_traveled = 0.0  # sirve a las torres para atacar al más adelantado
        self.reached_end = False
        self.direction = (1.0, 0.0)   # hacia dónde mira (para los ojos)
        self.hit_timer = 0.0

    def move(self, dt):
        """Avanza por el camino. Si le sobra recorrido al llegar a un punto, sigue hacia el siguiente."""
        self.hit_timer = max(0.0, self.hit_timer - dt)
        remaining = self.speed * dt
        while remaining > 0 and not self.reached_end:
            destino_x, destino_y = self.path[self.next_point]
            dx = destino_x - self.x
            dy = destino_y - self.y
            distancia = (dx ** 2 + dy ** 2) ** 0.5
            if distancia > 0:
                self.direction = (dx / distancia, dy / distancia)

            if distancia <= remaining:
                # Llegamos al punto: nos colocamos encima y pasamos al siguiente
                self.x, self.y = destino_x, destino_y
                self.distance_traveled += distancia
                remaining -= distancia
                self.next_point += 1
                if self.next_point >= len(self.path):
                    self.reached_end = True
            else:
                # Avanzamos lo que nos queda en la dirección del destino
                self.x += dx / distancia * remaining
                self.y += dy / distancia * remaining
                self.distance_traveled += remaining
                remaining = 0

    def take_damage(self, amount):
        """Resta vida. Devuelve True si el enemigo muere con este golpe."""
        if self.is_dead():
            return False
        self.health -= amount
        self.hit_timer = self.HIT_FLASH
        return self.is_dead()

    def is_dead(self):
        return self.health <= 0

    # ------------------------------------------------------------------
    # Dibujo
    # ------------------------------------------------------------------
    def draw(self, pantalla):
        x, y, r = int(self.x), int(self.y), self.radius
        self.draw_trail(pantalla, x, y)
        draw_shadow(pantalla, x, y, r)

        body = blend(self.color, WHITE, 0.75) if self.hit_timer > 0 else self.color
        pygame.draw.circle(pantalla, darken(body, 0.5), (x, y), r)          # contorno
        pygame.draw.circle(pantalla, body, (x, y), r - 1.5)
        pygame.draw.circle(pantalla, darken(body, 0.18), (x + r * 0.15, y + r * 0.2), r * 0.7)  # volumen
        pygame.draw.circle(pantalla, body, (x - r * 0.1, y - r * 0.1), r * 0.62)
        pygame.draw.circle(pantalla, lighten(body, 0.6), (x - r * 0.35, y - r * 0.38), r * 0.28)  # brillo
        self.draw_details(pantalla, x, y)
        self.draw_eyes(pantalla, x, y)
        self.draw_health_bar(pantalla, x, y)

    def draw_trail(self, pantalla, x, y):
        """Gancho para estelas u otros efectos bajo el cuerpo (por defecto, nada)."""

    def draw_details(self, pantalla, x, y):
        """Gancho para adornos del cuerpo (por defecto, nada)."""

    def draw_eyes(self, pantalla, x, y):
        dx, dy = self.direction
        px, py = -dy, dx
        r = self.radius
        eye_r = max(2, r * 0.28)
        for side in (-1, 1):
            ex = x + dx * r * 0.38 + px * r * 0.4 * side
            ey = y + dy * r * 0.38 + py * r * 0.4 * side
            pygame.draw.circle(pantalla, WHITE, (ex, ey), eye_r)
            pygame.draw.circle(pantalla, (15, 15, 15), (ex + dx * eye_r * 0.4, ey + dy * eye_r * 0.4), max(1, eye_r * 0.55))

    def draw_health_bar(self, pantalla, x, y):
        if self.health >= self.max_health:
            return  # solo se ve cuando ya ha recibido daño
        width = self.radius * 2 + 8
        left = x - width // 2
        top = y - self.radius - 10
        ratio = max(self.health, 0) / self.max_health
        if ratio > 0.5:
            color = (80, 220, 80)
        elif ratio > 0.25:
            color = (240, 200, 50)
        else:
            color = (235, 70, 60)
        pygame.draw.rect(pantalla, (20, 20, 20), (left - 1, top - 1, width + 2, 6), border_radius=3)
        pygame.draw.rect(pantalla, color, (left, top, max(1, int(width * ratio)), 4), border_radius=2)


class BasicEnemy(Enemy):
    """Enemigo básico: rojo, equilibrado."""
    BASE_HEALTH = 30
    SPEED = 80
    DAMAGE = 5
    REWARD = 10
    RADIUS = 10
    COLOR = (230, 50, 50)


class HeavyEnemy(Enemy):
    """Enemigo pesado: azul y acorazado, lento y con mucha vida."""
    BASE_HEALTH = 100
    SPEED = 45
    DAMAGE = 15
    REWARD = 25
    RADIUS = 15
    COLOR = (50, 90, 220)

    def draw_details(self, pantalla, x, y):
        # Anillo de armadura con remaches
        r = self.radius
        pygame.draw.circle(pantalla, (170, 180, 200), (x, y), r - 1, 3)
        for px, py in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            pygame.draw.circle(pantalla, (225, 230, 240), (x + px * (r - 2.5), y + py * (r - 2.5)), 1.5)


class FastEnemy(Enemy):
    """Enemigo rápido: verde, poca vida pero corre mucho (deja estela)."""
    BASE_HEALTH = 15
    SPEED = 140
    DAMAGE = 3
    REWARD = 8
    RADIUS = 8
    COLOR = (60, 220, 60)

    def draw_trail(self, pantalla, x, y):
        dx, dy = self.direction
        r = self.radius
        for i in range(3, 0, -1):
            tx, ty = x - dx * r * 0.9 * i, y - dy * r * 0.9 * i
            # Se mezcla con el color del camino para simular transparencia
            color = blend(self.color, PATH_COLOR, 0.35 + 0.18 * i)
            pygame.draw.circle(pantalla, color, (tx, ty), r * (1 - 0.22 * i))
