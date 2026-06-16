

# ── Screen ──────────────────────────────────────────────────────────────────
SCREEN_WIDTH: int = 900
SCREEN_HEIGHT: int = 600
FPS: int = 60
TITLE: str = "Shotgun Hero"

# ── Physics ─────────────────────────────────────────────────────────────────
GRAVITY: float = 0.6          
JUMP_STRENGTH: float = -14.0  
PLAYER_SPEED: int = 5        

# ── Combat ──────────────────────────────────────────────────────────────────
BULLET_SPEED: int = 12
BULLET_DAMAGE: int = 30
PLAYER_MAX_HEALTH: int = 2000
ENEMY_BASE_HEALTH: int = 60  

# ── Levels ──────────────────────────────────────────────────────────────────
TOTAL_LEVELS: int = 10

# Maps level number (1-10) to background image filename
LEVEL_BACKGROUNDS: dict[int, str] = {
    1:  "1.png",
    2:  "2.png",
    3:  "3.png",
    4:  "4.png",
    5:  "5.png",
    6:  "6.png",
    7:  "7.png",
    8:  "8.png",
    9:  "9.png",
    10: "10.png",
}

# How many enemies must be defeated to clear each level
ENEMIES_PER_LEVEL: dict[int, int] = {
    level: 3 + level  
    for level in range(1, TOTAL_LEVELS + 1)
}

# ── Enemy sprite sheets (spritesheet row index → filename) ──────────────────
ENEMY_SPRITES: list[str] = [
    "enemies-3.png",
    "enemies-4.png",
    "enemies-5.png",
    "enemies-6.png",
    "enemies-7.png",
    "enemies-8.png",
]

# ── Colours (R, G, B) ───────────────────────────────────────────────────────
WHITE  = (255, 255, 255)
BLACK  = (0,   0,   0)
RED    = (220, 50,  50)
GREEN  = (50,  200, 50)
YELLOW = (255, 220, 0)
BLUE   = (50,  100, 220)
ORANGE = (255, 140, 0)
DARK   = (20,  20,  30)