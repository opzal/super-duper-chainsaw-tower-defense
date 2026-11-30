# Constantes globales del Tower Defense

# --- Pantalla ---
# El mapa ocupa la parte de arriba y el panel de control va debajo.
MAP_WIDTH = 800
MAP_HEIGHT = 600
PANEL_HEIGHT = 90
SCREEN_WIDTH = MAP_WIDTH
SCREEN_HEIGHT = MAP_HEIGHT + PANEL_HEIGHT

FPS = 60
MAX_DT = 0.05  # segundos; evita saltos enormes si la ventana se congela

# --- Colores ---
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_GREEN = (0, 255, 0)
COLOR_RED = (255, 0, 0)
COLOR_BLUE = (0, 0, 255)

BACKGROUND_COLOR = (58, 132, 58)   # césped
PATH_COLOR = (196, 164, 112)
PATH_EDGE_COLOR = (132, 102, 66)
PANEL_COLOR = (30, 30, 36)
PANEL_TOP_COLOR = (48, 48, 60)
PANEL_BOTTOM_COLOR = (22, 22, 28)
PANEL_BORDER_COLOR = (70, 70, 80)
BUTTON_COLOR = (38, 38, 48)
BUTTON_SELECTED_COLOR = (60, 60, 76)
STONE_COLOR = (122, 122, 134)
TEXT_COLOR = (235, 235, 235)
MUTED_TEXT_COLOR = (150, 150, 160)
VALID_PLACEMENT_COLOR = (80, 220, 80)
INVALID_PLACEMENT_COLOR = (230, 60, 60)
MONEY_COLOR = (255, 215, 0)

# --- Camino ---
# Los enemigos van del primer punto al último, en orden.
PATH = [
    (0, 100),
    (600, 100),
    (600, 300),
    (200, 300),
    (200, 500),
    (800, 500),
]
PATH_WIDTH = 40

# --- Jugador ---
STARTING_HEALTH = 100
STARTING_MONEY = 150

# --- Oleadas ---
FIRST_WAVE_ENEMIES = 6        # enemigos de la primera oleada
ENEMIES_PER_WAVE = 2          # enemigos extra en cada oleada nueva
HEALTH_GROWTH_PER_WAVE = 0.12  # +12 % de vida enemiga por oleada
SPAWN_INTERVAL = (0.5, 1.2)   # segundos entre enemigos (mínimo, máximo)
WAVE_CLEAR_BONUS = 20         # dinero base al limpiar una oleada
WAVE_CLEAR_BONUS_PER_WAVE = 5  # dinero extra por número de oleada

# --- Tipografía ---
# Se usa la primera fuente instalada de la lista; si no hay ninguna, la de Pygame.
UI_FONT = "segoeui,arial,helvetica"

# --- Rutas de recursos ---
FONT_PATH = "assets/fonts/"
SOUND_PATH = "assets/sounds/"
SPRITE_PATH = "assets/sprites/"
