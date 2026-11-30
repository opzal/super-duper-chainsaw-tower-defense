import random

import game.enemy as enemy
from settings import (
    FIRST_WAVE_ENEMIES,
    ENEMIES_PER_WAVE,
    HEALTH_GROWTH_PER_WAVE,
    SPAWN_INTERVAL,
)


class Level:
    """Gestiona las oleadas infinitas: qué enemigos salen, cuándo y si la oleada ha terminado."""

    def __init__(self, path):
        self.path = path
        self.reset()

    def reset(self):
        self.current_wave = 0
        self.enemy_amount = FIRST_WAVE_ENEMIES
        self.ENEMIES = []        # enemigos vivos en el mapa
        self.spawn_queue = []    # clases de enemigo que faltan por salir
        self.spawn_timer = 0.0
        self.wave_in_progress = False
        self.update_probabilities()

    def update_probabilities(self):
        """Probabilidades (%) de cada tipo. Cuantas más oleadas, más rápidos y pesados."""
        wave = max(self.current_wave, 1)
        self.FAST_ENEMY_PROB = min(5 + 3 * (wave - 1), 30)
        self.HEAVY_ENEMY_PROB = min(10 + 2 * (wave - 1), 30)
        self.BASIC_ENEMY_PROB = 100 - self.FAST_ENEMY_PROB - self.HEAVY_ENEMY_PROB

    def health_multiplier(self):
        return 1 + HEALTH_GROWTH_PER_WAVE * (self.current_wave - 1)

    def start_wave(self):
        """Lanza la siguiente oleada si no hay otra en curso. Devuelve True si arranca."""
        if self.wave_in_progress:
            return False
        self.current_wave += 1
        self.enemy_amount = FIRST_WAVE_ENEMIES + ENEMIES_PER_WAVE * (self.current_wave - 1)
        self.update_probabilities()
        self.wave_filler()
        self.spawn_timer = 0.0  # el primer enemigo sale en cuanto empieza la oleada
        self.wave_in_progress = True
        return True

    def wave_filler(self):
        """Prepara la cola de enemigos de la oleada según las probabilidades."""
        self.spawn_queue = []
        for _ in range(self.enemy_amount):
            spawn_chance = random.randint(1, 100)
            if spawn_chance <= self.FAST_ENEMY_PROB:
                self.spawn_queue.append(enemy.FastEnemy)
            elif spawn_chance <= self.FAST_ENEMY_PROB + self.HEAVY_ENEMY_PROB:
                self.spawn_queue.append(enemy.HeavyEnemy)
            else:
                self.spawn_queue.append(enemy.BasicEnemy)

    def update(self, dt):
        """Saca enemigos de la cola y los mueve. Devuelve los que han llegado al final."""
        if self.spawn_queue:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                enemy_class = self.spawn_queue.pop(0)
                self.ENEMIES.append(enemy_class(self.path, self.health_multiplier()))
                # En vez de time.sleep (que congelaría el juego) usamos un temporizador
                self.spawn_timer = random.uniform(*SPAWN_INTERVAL)

        escaped = []
        for e in self.ENEMIES:
            e.move(dt)
            if e.reached_end:
                escaped.append(e)
        self.ENEMIES = [e for e in self.ENEMIES if not e.reached_end and not e.is_dead()]
        return escaped

    def remove_dead(self):
        self.ENEMIES = [e for e in self.ENEMIES if not e.is_dead()]

    def enemies_left(self):
        return len(self.ENEMIES) + len(self.spawn_queue)

    def is_wave_complete(self):
        """True una sola vez, justo cuando se limpia la oleada en curso."""
        if self.wave_in_progress and not self.spawn_queue and not self.ENEMIES:
            self.wave_in_progress = False
            return True
        return False
