# config.py
# --- ekonomia i walka (raport 4) ---
STARTING_MONEY = 200
BASE_HP = 10

# statystyki wrogów
ENEMY_TYPES = {
    "normal": {"speed": 2, "hp": 100, "radius": 15, "color": (200, 0, 0), "reward": 15},
    "fast": {"speed": 4, "hp": 40, "radius": 10, "color": (255, 150, 0), "reward": 10},
    "tank": {"speed": 1, "hp": 350, "radius": 20, "color": (100, 0, 0), "reward": 30}
}

# statystyki wież
TOWER_TYPES = {
    "rapid": {"cost": 50, "range": 120, "cooldown": 30, "damage": 15, "color": (0, 100, 255), "bullet_speed": 12},
    "sniper": {"cost": 100, "range": 250, "cooldown": 90, "damage": 80, "color": (150, 0, 255), "bullet_speed": 25}
}

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 680
UI_HEIGHT = 80  # Wysokość panelu dolnego
FPS = 60

TILE_SIZE = 40

ROWS = (WINDOW_HEIGHT - UI_HEIGHT) // TILE_SIZE
COLS = WINDOW_WIDTH // TILE_SIZE

TILE_GRASS = 0
TILE_PATH = 1
TILE_OBSTACLE = 2

COLORS = {
    TILE_GRASS: (34, 139, 34),
    TILE_PATH: (210, 180, 140),
    TILE_OBSTACLE: (105, 105, 105),
    "GRID_LINE": (50, 50, 50),
    "BG": (0, 0, 0),
    "UI_BG": (40, 40, 40),      # Tło panelu przycisków
    "BTN_NORMAL": (70, 70, 70),  # Kolor przycisku
    "BTN_ACTIVE": (100, 150, 100)  # Kolor wciśniętego przycisku
}
