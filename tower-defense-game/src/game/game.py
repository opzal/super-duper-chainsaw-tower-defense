import math

import pygame

from game.effects import Effects
from game.graphics import (
    castle_rect,
    draw_coin,
    draw_enemy_icon,
    draw_flag,
    draw_heart,
    draw_pill,
    render_background,
    render_foreground,
    render_panel,
)
from game.level import Level
from game.player import Player
from game.tower import BasicTower, FastTower, HeavyTower
from settings import (
    MAP_WIDTH,
    MAP_HEIGHT,
    PANEL_HEIGHT,
    PATH,
    PATH_WIDTH,
    PANEL_BORDER_COLOR,
    BUTTON_COLOR,
    BUTTON_SELECTED_COLOR,
    TEXT_COLOR,
    MUTED_TEXT_COLOR,
    INVALID_PLACEMENT_COLOR,
    MONEY_COLOR,
    STARTING_HEALTH,
    STARTING_MONEY,
    WAVE_CLEAR_BONUS,
    WAVE_CLEAR_BONUS_PER_WAVE,
    UI_FONT,
)
from utils.helpers import calculate_distance, distance_to_path

# Torres que se pueden construir, en el orden de las teclas 1, 2 y 3
TOWER_TYPES = [BasicTower, FastTower, HeavyTower]
TOWER_KEYS = {
    pygame.K_1: 0, pygame.K_KP1: 0,
    pygame.K_2: 1, pygame.K_KP2: 1,
    pygame.K_3: 2, pygame.K_KP3: 2,
}


class Game:
    """Une jugador, oleadas y torres: eventos, actualización y dibujo de la partida."""

    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont(UI_FONT, 17, bold=True)
        self.small_font = pygame.font.SysFont(UI_FONT, 12, bold=True)
        self.notice_font = pygame.font.SysFont(UI_FONT, 21, bold=True)
        self.big_font = pygame.font.SysFont(UI_FONT, 44, bold=True)
        # Lo que no cambia se dibuja una sola vez
        self.background = render_background()
        self.foreground = render_foreground()
        self.panel_background = render_panel(MAP_WIDTH, PANEL_HEIGHT)
        self.tower_buttons = [
            pygame.Rect(10 + i * 160, MAP_HEIGHT + 10, 150, PANEL_HEIGHT - 20)
            for i in range(len(TOWER_TYPES))
        ]
        self.effects = Effects((MAP_WIDTH, MAP_HEIGHT))
        self.reset()

    # ------------------------------------------------------------------
    # Inicio de partida
    # ------------------------------------------------------------------
    def reset(self):
        self.player = Player(health=STARTING_HEALTH, resources=STARTING_MONEY)
        self.level = Level(PATH)
        self.towers = []
        self.selected_tower = BasicTower
        self.effects.clear()
        self.notice = None          # (texto, color, segundos restantes)
        self.game_over = False
        self.speed = 1

    # ------------------------------------------------------------------
    # Eventos
    # ------------------------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            self._handle_key(event.key)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self._handle_left_click(event.pos)
            elif event.button == 3:
                self.selected_tower = None

    def _handle_key(self, key):
        if self.game_over:
            if key == pygame.K_r:
                self.reset()
            return
        if key in TOWER_KEYS:
            self.selected_tower = TOWER_TYPES[TOWER_KEYS[key]]
        elif key == pygame.K_ESCAPE:
            self.selected_tower = None
        elif key == pygame.K_SPACE:
            if self.level.start_wave():
                self._show_notice(f"¡Oleada {self.level.current_wave}!", TEXT_COLOR, 1.5)
        elif key == pygame.K_f:
            self.speed = 2 if self.speed == 1 else 1

    def _handle_left_click(self, pos):
        if self.game_over:
            return
        for i, rect in enumerate(self.tower_buttons):
            if rect.collidepoint(pos):
                self.selected_tower = TOWER_TYPES[i]
                return
        if pos[1] >= MAP_HEIGHT or self.selected_tower is None:
            return
        self._try_place_tower(self.selected_tower, *pos)

    # ------------------------------------------------------------------
    # Colocación de torres
    # ------------------------------------------------------------------
    def placement_error(self, tower_class, x, y):
        """Devuelve el motivo por el que no se puede construir aquí, o None si se puede."""
        r = tower_class.RADIUS
        if x - r < 0 or x + r > MAP_WIDTH or y - r < 0 or y + r > MAP_HEIGHT:
            return "Fuera del mapa"
        if distance_to_path((x, y), PATH) < PATH_WIDTH / 2 + r:
            return "No se puede construir sobre el camino"
        if castle_rect().inflate(2 * r, 2 * r).collidepoint(x, y):
            return "No se puede construir sobre el castillo"
        for tower in self.towers:
            if calculate_distance((x, y), (tower.x, tower.y)) < tower.radius + r + 2:
                return "Demasiado cerca de otra torre"
        if self.player.resources < tower_class.COST:
            return "Dinero insuficiente"
        return None

    def _try_place_tower(self, tower_class, x, y):
        error = self.placement_error(tower_class, x, y)
        if error:
            self._show_notice(error, INVALID_PLACEMENT_COLOR, 1.5)
            return False
        self.player.spend_resources(tower_class.COST)
        self.towers.append(tower_class(x, y))
        self.effects.burst(x, y, (200, 200, 210), count=10, speed=(20, 70), size=(2, 4), life=(0.2, 0.4))
        return True

    # ------------------------------------------------------------------
    # Actualización
    # ------------------------------------------------------------------
    def update(self, dt):
        self._update_effects(dt)
        if self.game_over:
            return
        dt *= self.speed

        # 1. Enemigos: salen de la cola y avanzan; los que llegan al final quitan vida
        for enemy in self.level.update(dt):
            self.player.take_damage(enemy.damage)
            self.effects.damage_flash()
            self.effects.floating_text(f"-{enemy.damage}", enemy.x - 40, enemy.y - 20, INVALID_PLACEMENT_COLOR)

        # 2. Torres: disparan y cada enemigo abatido da dinero
        for tower in self.towers:
            target = tower.update(dt, self.level.ENEMIES)
            if target is None:
                continue
            self.effects.sparks(target.x, target.y, tower.color, count=3 + tower.damage // 10)
            if target.is_dead():
                self.player.gain_resources(target.reward)
                self.effects.burst(target.x, target.y, target.color)
                self.effects.floating_text(f"+{target.reward}", target.x, target.y - 10, MONEY_COLOR)
        self.level.remove_dead()

        # 3. ¿Fin de la partida o de la oleada?
        if not self.player.is_alive():
            self.game_over = True
            return
        if self.level.is_wave_complete():
            wave = self.level.current_wave
            bonus = WAVE_CLEAR_BONUS + WAVE_CLEAR_BONUS_PER_WAVE * wave
            self.player.gain_resources(bonus)
            self._show_notice(f"¡Oleada {wave} superada! +{bonus} € de bonus", MONEY_COLOR, 3)

    def _update_effects(self, dt):
        self.effects.update(dt)
        if self.notice:
            message, color, timer = self.notice
            self.notice = (message, color, timer - dt) if timer - dt > 0 else None

    def _show_notice(self, message, color, seconds):
        self.notice = (message, color, seconds)

    # ------------------------------------------------------------------
    # Dibujo (de abajo arriba: terreno, torres, enemigos, efectos, interfaz)
    # ------------------------------------------------------------------
    def draw(self):
        self.screen.blit(self.background, (0, 0))
        mouse = pygame.mouse.get_pos()

        hovered = next((t for t in self.towers if calculate_distance(mouse, (t.x, t.y)) <= t.radius), None)
        if hovered:
            hovered.draw_range(self.screen, hovered.x, hovered.y, hovered.color)
        for tower in self.towers:
            tower.draw(self.screen)
        for enemy in self.level.ENEMIES:
            enemy.draw(self.screen)
        for tower in self.towers:
            tower.draw_shot(self.screen)
        self.effects.draw(self.screen, self.font)
        self.screen.blit(self.foreground, (0, 0))

        mouse_on_map = pygame.mouse.get_focused() and mouse[1] < MAP_HEIGHT
        if self.selected_tower and mouse_on_map and not self.game_over and not hovered:
            valid = self.placement_error(self.selected_tower, *mouse) is None
            self.selected_tower.draw_preview(self.screen, *mouse, valid)

        self.effects.draw_flash(self.screen)
        self._draw_banner()
        self._draw_panel()
        if self.game_over:
            self._draw_game_over()

    def _draw_banner(self):
        if self.game_over:
            return
        message = None
        if self.notice:
            message, color, _ = self.notice
        elif not self.level.wave_in_progress:
            message, color = f"Pulsa ESPACIO para lanzar la oleada {self.level.current_wave + 1}", TEXT_COLOR
        if message:
            self._draw_label(message, self.notice_font, color, (MAP_WIDTH // 2, 36))
        help_text = "Clic: construir  ·  1/2/3: torre  ·  Espacio: oleada  ·  F: velocidad  ·  Esc: cancelar"
        self._draw_label(help_text, self.small_font, (215, 225, 215), (MAP_WIDTH // 2, MAP_HEIGHT - 16), alpha=110)

    def _draw_label(self, text, font, color, center, alpha=150):
        surface = font.render(text, True, color)
        rect = surface.get_rect(center=center)
        pill = rect.inflate(28, 10)
        draw_pill(self.screen, pill, alpha=alpha, radius=pill.height // 2)
        self.screen.blit(surface, rect)

    def _draw_panel(self):
        self.screen.blit(self.panel_background, (0, MAP_HEIGHT))

        # Botones de torres
        for i, (rect, tower_class) in enumerate(zip(self.tower_buttons, TOWER_TYPES)):
            selected = tower_class is self.selected_tower
            affordable = self.player.resources >= tower_class.COST
            pygame.draw.rect(self.screen, BUTTON_SELECTED_COLOR if selected else BUTTON_COLOR, rect, border_radius=8)
            pygame.draw.rect(self.screen, tower_class.COLOR if selected else PANEL_BORDER_COLOR, rect, 2, border_radius=8)
            tower_class.draw_body(self.screen, rect.x + 26, rect.y + 28, angle=-math.pi / 4, scale=0.8, shadow=False)
            self._blit_text(f"{i + 1}. {tower_class.NAME}", self.font, TEXT_COLOR, (rect.x + 54, rect.y + 6))
            draw_coin(self.screen, rect.x + 61, rect.y + 39, 6)
            cost_color = MONEY_COLOR if affordable else INVALID_PLACEMENT_COLOR
            self._blit_text(str(tower_class.COST), self.font, cost_color, (rect.x + 72, rect.y + 39), anchor="midleft")
            stats = f"Daño {tower_class.DAMAGE} · {tower_class.FIRE_RATE:g}/s · Alc. {tower_class.RANGE}"
            self._blit_text(stats, self.small_font, MUTED_TEXT_COLOR, (rect.centerx, rect.bottom - 4), anchor="midbottom")
            if not affordable:
                draw_pill(self.screen, rect, alpha=90, radius=8)

        # Estado de la partida
        x1, x2 = 510, 650
        row1, row2 = MAP_HEIGHT + 28, MAP_HEIGHT + 60
        health_color = TEXT_COLOR if self.player.health > 30 else INVALID_PLACEMENT_COLOR
        draw_heart(self.screen, x1 + 8, row1)
        self._blit_text(f"Vida {self.player.health}", self.font, health_color, (x1 + 24, row1), anchor="midleft")
        draw_coin(self.screen, x1 + 8, row2, 8)
        self._blit_text(f"{self.player.resources} €", self.font, MONEY_COLOR, (x1 + 24, row2), anchor="midleft")
        draw_flag(self.screen, x2 + 8, row1)
        self._blit_text(f"Oleada {self.level.current_wave}", self.font, TEXT_COLOR, (x2 + 24, row1), anchor="midleft")
        enemies = self.level.enemies_left() if self.level.wave_in_progress else 0
        draw_enemy_icon(self.screen, x2 + 8, row2)
        self._blit_text(f"Enemigos {enemies}", self.font, TEXT_COLOR, (x2 + 24, row2), anchor="midleft")
        speed_color = MONEY_COLOR if self.speed > 1 else MUTED_TEXT_COLOR
        self._blit_text(f"x{self.speed}", self.small_font, speed_color, (MAP_WIDTH - 8, MAP_HEIGHT + 6), anchor="topright")

    def _draw_game_over(self):
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        cx, cy = MAP_WIDTH // 2, MAP_HEIGHT // 2
        box = pygame.Rect(0, 0, 440, 190)
        box.center = (cx, cy)
        draw_pill(self.screen, box, alpha=230, radius=16, color=(22, 22, 30))
        pygame.draw.rect(self.screen, INVALID_PLACEMENT_COLOR, box, 2, border_radius=16)
        self._blit_text("FIN DE LA PARTIDA", self.big_font, INVALID_PLACEMENT_COLOR, (cx, cy - 40), anchor="center")
        survived = max(self.level.current_wave - 1, 0)
        self._blit_text(f"Oleadas superadas: {survived}", self.font, TEXT_COLOR, (cx, cy + 18), anchor="center")
        self._blit_text("Pulsa R para jugar otra vez", self.font, MONEY_COLOR, (cx, cy + 52), anchor="center")

    def _blit_text(self, text, font, color, pos, anchor="topleft"):
        surface = font.render(text, True, color)
        rect = surface.get_rect(**{anchor: (int(pos[0]), int(pos[1]))})
        self.screen.blit(surface, rect)
