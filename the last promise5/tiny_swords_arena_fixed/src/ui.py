from __future__ import annotations

import pygame

from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_TOP, WHITE, GOLD, RED
from src.core.assets import Assets
from src.entities import trim_surface, draw_shadow


NIGHT_TINT = (26, 44, 86, 88)
STAR_COLOR = (225, 232, 255)
TEXT_BROWN = (73, 51, 31)
TEXT_DARK = (42, 30, 22)
TEXT_BLUE = (193, 227, 255)
TEXT_GOLD = (245, 205, 110)


def outlined_text(font: pygame.font.Font, text: str, color: tuple[int, int, int], outline: tuple[int, int, int], thickness: int = 2) -> pygame.Surface:
    base = font.render(text, True, color)
    surf = pygame.Surface((base.get_width() + thickness * 2, base.get_height() + thickness * 2), pygame.SRCALPHA)
    for dx in range(-thickness, thickness + 1):
        for dy in range(-thickness, thickness + 1):
            if dx == 0 and dy == 0:
                continue
            surf.blit(font.render(text, True, outline), (dx + thickness, dy + thickness))
    surf.blit(base, (thickness, thickness))
    return surf


def draw_star_field(surface: pygame.Surface, time_value: float, star_points: list[tuple[int, int, int]]) -> None:
    for index, (x, y, size) in enumerate(star_points):
        alpha = 145 + int(70 * ((time_value * 1.8 + index * 0.47) % 1.0))
        star = pygame.Surface((size * 4, size * 4), pygame.SRCALPHA)
        color = (*STAR_COLOR, max(90, min(255, alpha)))
        cx = cy = size * 2
        pygame.draw.line(star, color, (cx - size, cy), (cx + size, cy), 1)
        pygame.draw.line(star, color, (cx, cy - size), (cx, cy + size), 1)
        star.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MIN)
        surface.blit(star, (x, y))


def draw_night_overlay(surface: pygame.Surface, alpha: int = 88) -> None:
    tint = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    tint.fill((26, 44, 86, alpha))
    surface.blit(tint, (0, 0))


def draw_moon(surface: pygame.Surface, center: tuple[int, int], radius: int) -> None:
    glow = pygame.Surface((radius * 6, radius * 6), pygame.SRCALPHA)
    pygame.draw.circle(glow, (218, 229, 255, 35), (radius * 3, radius * 3), radius * 2)
    pygame.draw.circle(glow, (245, 248, 255, 235), (radius * 3, radius * 3), radius)
    pygame.draw.circle(glow, (210, 220, 246, 220), (radius * 3 + radius // 4, radius * 3 - radius // 6), radius // 5)
    glow_rect = glow.get_rect(center=center)
    surface.blit(glow, glow_rect)


class MenuView:
    def __init__(self, assets: Assets) -> None:
        self.assets = assets
        self.time = 0.0
        self.water = assets.image("Terrain/Tileset/Water Background color.png")
        self.tile = assets.crop("Terrain/Tileset/Tilemap_color1.png", (64, 64, 64, 64))

        self.castle = trim_surface(assets.scaled("Buildings/Blue Buildings/Castle.png", (208, 164)))
        self.red_castle = trim_surface(assets.scaled("Buildings/Red Buildings/Castle.png", (198, 160)))
        self.tent = trim_surface(assets.scaled("Buildings/Blue Buildings/Archery.png", (112, 98)))
        self.tower = trim_surface(assets.scaled("Buildings/Blue Buildings/Tower.png", (92, 128)))
        self.tree_left = trim_surface(assets.frames("Terrain/Resources/Wood/Trees/Tree1.png", (192, 256), scale=0.55, count=1)[0])
        self.tree_right = trim_surface(assets.frames("Terrain/Resources/Wood/Trees/Tree2.png", (192, 256), scale=0.55, count=1)[0])
        self.bush = trim_surface(assets.frames("Terrain/Decorations/Bushes/Bushe2.png", (128, 128), scale=0.68, count=1)[0])
        self.rock = trim_surface(assets.scaled("Terrain/Decorations/Rocks/Rock2.png", (72, 72)))
        self.coin = trim_surface(assets.scaled("UI Elements/UI Elements/Icons/Icon_03.png", (28, 28)))
        self.crate_gold = trim_surface(assets.scaled("Terrain/Resources/Gold/Gold Resource/Gold_Resource.png", (48, 48)))
        self.wood_log = trim_surface(assets.scaled("UI Elements/UI Elements/Icons/Icon_02.png", (32, 32)))

        self.hero_frames = assets.frames("Units/Blue Units/Warrior/Warrior_Idle.png", (192, 192), scale=0.72)
        self.button_start = assets.scaled("UI Elements/UI Elements/Buttons/BigBlueButton_Regular.png", (350, 118))
        self.paper = assets.scaled("UI Elements/UI Elements/Papers/RegularPaper.png", (720, 300))
        self.small_button = assets.scaled("UI Elements/UI Elements/Buttons/SmallBlueSquareButton_Regular.png", (82, 82))
        self.gear_icon = assets.scaled("UI Elements/UI Elements/Icons/Icon_10.png", (34, 34))
        self.help_icon = assets.scaled("UI Elements/UI Elements/Icons/Icon_11.png", (34, 34))
        self.stats_icon = assets.scaled("UI Elements/UI Elements/Icons/Icon_05.png", (34, 34))
        self.trophy_icon = assets.scaled("UI Elements/UI Elements/Icons/Icon_06.png", (34, 34))
        self.avatar = assets.scaled("UI Elements/UI Elements/Human Avatars/Avatars_01.png", (88, 88))
        self.banner = assets.scaled("UI Elements/UI Elements/Banners/Banner.png", (260, 86))
        self.fire_frames = assets.frames("Particle FX/Fire_01.png", (192, 192), scale=0.24)
        self.start_button_rect = pygame.Rect(0, 0, 320, 92)
        self.bottom_button_rects: list[pygame.Rect] = []
        self.star_points = [
            (64, 34, 2), (138, 85, 2), (240, 52, 3), (318, 92, 2), (420, 46, 2),
            (575, 78, 3), (650, 38, 2), (755, 72, 2), (890, 48, 3), (1012, 86, 2), (1156, 52, 2),
        ]

    def update(self, dt: float) -> None:
        self.time += dt

    def is_start_clicked(self, pos: tuple[int, int]) -> bool:
        return self.start_button_rect.collidepoint(pos)

    def _draw_static_object(self, surface: pygame.Surface, image: pygame.Surface, foot: tuple[int, int], shadow_w: int, shadow_h: int = 16) -> None:
        draw_shadow(surface, (foot[0], foot[1] - 5), shadow_w, shadow_h)
        surface.blit(image, image.get_rect(midbottom=foot))

    def draw(self, surface: pygame.Surface, title_font: pygame.font.Font, font: pygame.font.Font, small: pygame.font.Font) -> None:
        for y in range(0, SCREEN_HEIGHT, 64):
            for x in range(0, SCREEN_WIDTH, 64):
                surface.blit(self.tile if y > GROUND_TOP else self.water, (x, y))

        draw_moon(surface, (1080, 86), 20)
        draw_star_field(surface, self.time, self.star_points)

        center_x = SCREEN_WIDTH // 2
        self._draw_static_object(surface, self.castle, (128, 364), 120, 16)
        self._draw_static_object(surface, self.red_castle, (1146, 340), 118, 16)
        self._draw_static_object(surface, self.tower, (180, 226), 74, 14)
        self._draw_static_object(surface, self.tent, (1048, 230), 68, 12)
        self._draw_static_object(surface, self.tree_left, (92, 712), 62, 14)
        self._draw_static_object(surface, self.tree_right, (1196, 712), 62, 14)
        self._draw_static_object(surface, self.bush, (1000, 694), 54, 12)
        self._draw_static_object(surface, self.bush, (188, 696), 54, 12)
        self._draw_static_object(surface, self.rock, (974, 610), 54, 12)
        self._draw_static_object(surface, self.rock, (290, 582), 54, 12)

        for pos in [(874, 376), (972, 408), (328, 506), (1046, 566)]:
            draw_shadow(surface, (pos[0], pos[1] + 8), 24, 8)
            surface.blit(self.wood_log, self.wood_log.get_rect(center=pos))

        for pos in [(214, 436), (250, 422), (1076, 520)]:
            glow = pygame.Surface((44, 44), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 219, 95, 20), (22, 22), 18)
            surface.blit(glow, glow.get_rect(center=pos))
            surface.blit(self.coin, self.coin.get_rect(center=pos))

        fire = self.fire_frames[int(self.time * 12) % len(self.fire_frames)]
        fire_rect = fire.get_rect(center=(110, 548))
        fire_glow = pygame.Surface((120, 120), pygame.SRCALPHA)
        pygame.draw.circle(fire_glow, (255, 171, 60, 28), (60, 60), 40)
        surface.blit(fire_glow, fire_glow.get_rect(center=(110, 548)))
        draw_shadow(surface, (110, 580), 30, 9)
        surface.blit(fire, fire_rect)

        hero = self.hero_frames[int(self.time * 8) % len(self.hero_frames)]
        draw_shadow(surface, (center_x, 396), 40, 12)
        surface.blit(hero, hero.get_rect(center=(center_x, 354)))
        surface.blit(self.crate_gold, self.crate_gold.get_rect(center=(1086, 514)))

        draw_night_overlay(surface, 124)

        title_tiny = outlined_text(pygame.font.SysFont("georgia", 38, bold=True), "TINY", TEXT_GOLD, TEXT_DARK, 3)
        title_swords = outlined_text(pygame.font.SysFont("georgia", 64, bold=True), "SWORDS", TEXT_BLUE, TEXT_DARK, 4)
        surface.blit(self.avatar, self.avatar.get_rect(center=(center_x, 64)))
        surface.blit(title_tiny, title_tiny.get_rect(center=(center_x, 82)))
        surface.blit(title_swords, title_swords.get_rect(center=(center_x, 132)))

        arena_ribbon = pygame.Rect(0, 0, 206, 44)
        arena_ribbon.center = (center_x, 194)
        pygame.draw.rect(surface, (63, 96, 140), arena_ribbon, border_radius=14)
        pygame.draw.rect(surface, (200, 169, 107), arena_ribbon, 3, border_radius=14)
        arena_txt = outlined_text(pygame.font.SysFont("georgia", 26, bold=True), "ARENA", TEXT_GOLD, TEXT_DARK, 2)
        surface.blit(arena_txt, arena_txt.get_rect(center=arena_ribbon.center))

        panel_rect = pygame.Rect(0, 0, 620, 208)
        panel_rect.center = (center_x, 492)
        panel_shadow = panel_rect.move(0, 6)
        pygame.draw.rect(surface, (36, 24, 18, 72), panel_shadow, border_radius=22)
        pygame.draw.rect(surface, (236, 221, 188), panel_rect, border_radius=22)
        pygame.draw.rect(surface, (104, 82, 58), panel_rect, 4, border_radius=22)

        lines = [
            "ENTER / SPACE untuk mulai",
            "WASD / Arrow: bergerak",
            "SPACE: serang musuh",
            "Ambil gold dan wood untuk menambah score",
            "Tujuan: bertahan selama mungkin dan kalahkan wave musuh",
        ]
        menu_font = pygame.font.SysFont("georgia", 19, bold=False)
        for idx, line in enumerate(lines):
            text_img = menu_font.render(line, True, TEXT_BROWN)
            y = panel_rect.top + 28 + idx * 31
            surface.blit(text_img, text_img.get_rect(center=(center_x, y)))

        button_rect = pygame.Rect(0, 0, 260, 68)
        button_rect.center = (center_x, 662)
        self.start_button_rect = button_rect.inflate(-8, -8)
        pygame.draw.rect(surface, (66, 126, 180), button_rect, border_radius=18)
        pygame.draw.rect(surface, (33, 64, 98), button_rect, 4, border_radius=18)
        highlight = button_rect.inflate(-14, -14)
        pygame.draw.rect(surface, (97, 163, 222), highlight, border_radius=14)
        mulai = outlined_text(pygame.font.SysFont("georgia", 28, bold=True), "Mulai", WHITE, (33, 51, 77), 2)
        surface.blit(mulai, mulai.get_rect(center=button_rect.center))

        bottom_specs = [
            (88, 694, self.gear_icon),
            (176, 694, self.trophy_icon),
            (1102, 694, self.stats_icon),
            (1190, 694, self.help_icon),
        ]
        self.bottom_button_rects = []
        for x, y, icon in bottom_specs:
            btn_rect = self.small_button.get_rect(center=(x, y))
            self.bottom_button_rects.append(btn_rect)
            surface.blit(self.small_button, btn_rect)
            surface.blit(icon, icon.get_rect(center=btn_rect.center))


def draw_game_over(surface: pygame.Surface, title_font: pygame.font.Font, font: pygame.font.Font, score: int, wave: int) -> None:
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((12, 16, 22, 168))
    surface.blit(overlay, (0, 0))

    card = pygame.Rect(0, 0, 470, 208)
    card.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    pygame.draw.rect(surface, (44, 54, 74), card, border_radius=22)
    pygame.draw.rect(surface, (221, 211, 174), card, 4, border_radius=22)

    title = pygame.font.SysFont("georgia", 40, bold=True).render("GAME OVER", True, RED)
    surface.blit(title, title.get_rect(center=(card.centerx, card.top + 48)))

    info = pygame.font.SysFont("georgia", 24, bold=True).render(f"Score: {score}   |   Wave: {wave}", True, GOLD)
    surface.blit(info, info.get_rect(center=(card.centerx, card.top + 98)))

    hint = pygame.font.SysFont("georgia", 20, bold=False).render("Tekan R untuk restart atau ESC untuk menu", True, WHITE)
    surface.blit(hint, hint.get_rect(center=(card.centerx, card.top + 148)))


def draw_pause(surface: pygame.Surface, font: pygame.font.Font) -> None:
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 118))
    surface.blit(overlay, (0, 0))

    card = pygame.Rect(0, 0, 360, 160)
    card.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    pygame.draw.rect(surface, (44, 54, 74), card, border_radius=20)
    pygame.draw.rect(surface, (221, 211, 174), card, 4, border_radius=20)

    title = pygame.font.SysFont("georgia", 34, bold=True).render("PAUSE", True, GOLD)
    surface.blit(title, title.get_rect(center=(card.centerx, card.top + 40)))

    hint1 = pygame.font.SysFont("georgia", 20).render("Tekan P atau klik tombol pause", True, WHITE)
    hint2 = pygame.font.SysFont("georgia", 20).render("untuk melanjutkan permainan", True, WHITE)
    surface.blit(hint1, hint1.get_rect(center=(card.centerx, card.top + 86)))
    surface.blit(hint2, hint2.get_rect(center=(card.centerx, card.top + 114)))
