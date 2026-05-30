from pathlib import Path

# config.py berada di: project/src/config.py
# parents[1] = root project. Ini memperbaiki bug asset magenta yang muncul
# karena path asset sebelumnya keluar satu folder dari project.
ROOT_DIR = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT_DIR / "assets" / "tiny_swords"

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 768
FPS = 60
TITLE = "Tiny Swords Arena - Fixed Collision Map Edition"

GROUND_TOP = 96
PLAYER_MAX_HP = 120
PLAYER_SPEED = 225
PLAYER_SPRINT_SPEED = 310
PLAYER_ATTACK_DAMAGE = 34
PLAYER_ATTACK_COOLDOWN = 0.34

WHITE = (248, 244, 225)
INK = (32, 35, 42)
PANEL = (32, 39, 46)
GOLD = (246, 202, 86)
RED = (220, 74, 62)
GREEN = (78, 176, 104)
BLUE = (76, 157, 196)
