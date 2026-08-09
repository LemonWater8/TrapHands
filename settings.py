from pathlib import Path

# settings.py

# ------------------------------------------------------------
# Screen and maze settings
# ------------------------------------------------------------

MAZE_COLS = 11
MAZE_ROWS = 15

MAX_STAGE = 3


# ------------------------------------------------------------
# Player settings
# ------------------------------------------------------------

INITIAL_LIVES = 3


# ------------------------------------------------------------
# Time settings
# ------------------------------------------------------------

BASE_MOVE_INTERVAL = 1.0

STAGE_TIME_LIMIT = 90.0

HIT_BOMB_WINDOW = 1.0

A_BUTTON_COOLDOWN = 1.0


# ------------------------------------------------------------
# Tracking enemy settings
# ------------------------------------------------------------

TRACKING_MOVE_DIVISOR = 2


# ------------------------------------------------------------
# Stage difficulty settings
# ------------------------------------------------------------

STAGE_SETTINGS = {
    1: {
        "speed": 1.0,
        "random_enemies": 2,
        "tracking_enemies": 1,
    },
    2: {
        "speed": 1.8,
        "random_enemies": 4,
        "tracking_enemies": 2,
    },
    3: {
        "speed": 2.3,
        "random_enemies": 6,
        "tracking_enemies": 3,
    },
    4: {
        "speed": 2.0,
        "random_enemies": 4,
        "tracking_enemies": 2,
    },
    5: {
        "speed": 2.0,
        "random_enemies": 4,
        "tracking_enemies": 3,
    },
    6: {
        "speed": 2.0,
        "random_enemies": 5,
        "tracking_enemies": 3,
    },
}


# ------------------------------------------------------------
# Image paths
# ------------------------------------------------------------

# Resolve every asset from the directory that contains this file.
# This avoids depending on the process working directory, which can
# differ between desktop execution and an Android APK.
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
MODES_DIR = ASSETS_DIR / "modes"
ENEMIES_DIR = ASSETS_DIR / "enemys"

ENEMY1_IMAGE = str(ENEMIES_DIR / "enemy1.png")
ENEMY2_IMAGE = str(ENEMIES_DIR / "enemy2.png")
ITEM_IMAGE = str(MODES_DIR / "getitem.png")

TITLE_IMAGE = str(MODES_DIR / "title.png")
MENU_IMAGE = str(MODES_DIR / "menu.png")
GETITEM_IMAGE = str(MODES_DIR / "getitem.png")
EXIT_IMAGE = str(MODES_DIR / "exit.png")
GAMEOVER_IMAGE = str(MODES_DIR / "gameover.png")
END_IMAGE = str(MODES_DIR / "end.png")


# ------------------------------------------------------------
# Directions
# ------------------------------------------------------------

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

DIRECTIONS = [
    UP,
    DOWN,
    LEFT,
    RIGHT,
]


# ------------------------------------------------------------
# Score settings
# ------------------------------------------------------------

SCORE_MULTIPLIER = 10
HIGH_SCORE_FILE = "highscore.txt"

USEITEM_IMAGE = str(MODES_DIR / "useitem.png")
HIT_BOMB_SUCCESS_PAUSE = 0.5
HIT_BOMB_FLASH_DURATION = 0.16

# HIT_BOMB_WINDOW_TUNING:
# 0.20 = very strict
# 0.25 = strict
# 0.35 = current balanced setting
# 0.50 = forgiving
