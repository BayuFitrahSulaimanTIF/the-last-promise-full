from __future__ import annotations

import pygame

from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_TOP, WHITE, GOLD, RED
from src.core.assets import Assets
from src.entities import trim_surface, draw_shadow
from src.localization import LANGUAGE_ORDER, Localizer
from src.settings import SettingsManager


STAR_COLOR = (225, 232, 255)
TEXT_BROWN = (73, 51, 31)
TEXT_DARK = (42, 30, 22)
TEXT_BLUE = (193, 227, 255)
TEXT_GOLD = (245, 205, 110)
STONE_LIGHT = (181, 177, 183)
STONE_DARK = (100, 98, 105)
PAPER_BG = (236, 227, 201)
PAPER_ROW = (226, 215, 188)
ROW_BORDER = (190, 170, 131)
WOOD_DARK = (92, 63, 44)
WOOD_LIGHT = (132, 98, 67)
BLUE_BTN = (67, 127, 186)
BLUE_BTN_INNER = (95, 158, 217)
RED_BTN = (193, 99, 83)
SAVE_BLUE = (67, 127, 186)
SAVE_BLUE_INNER = (97, 163, 222)


def ui_font(size: int, bold: bool = False) -> pygame.font.Font:
    return pygame.font.Font(None, size)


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
    surface.blit(glow, glow.get_rect(center=center))


class MenuView:
    def __init__(self, assets: Assets, localizer: Localizer, settings: SettingsManager) -> None:
        self.assets = assets
        self.localizer = localizer
        self.settings = settings
        self.time = 0.0
        self.settings_open = False
        self.dragging_slider: str | None = None
        self.save_flash_timer = 0.0
        self.preview_state = dict(self.settings.data)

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
        self.small_button = assets.scaled("UI Elements/UI Elements/Buttons/SmallBlueSquareButton_Regular.png", (82, 82))
        self.gear_icon = assets.scaled("UI Elements/UI Elements/Icons/Icon_10.png", (34, 34))
        self.help_icon = assets.scaled("UI Elements/UI Elements/Icons/Icon_11.png", (34, 34))
        self.stats_icon = assets.scaled("UI Elements/UI Elements/Icons/Icon_05.png", (34, 34))
        self.trophy_icon = assets.scaled("UI Elements/UI Elements/Icons/Icon_06.png", (34, 34))
        self.avatar = assets.scaled("UI Elements/UI Elements/Human Avatars/Avatars_01.png", (88, 88))
        self.fire_frames = assets.frames("Particle FX/Fire_01.png", (192, 192), scale=0.24)

        self.start_button_rect = pygame.Rect(0, 0, 320, 92)
        self.settings_button_rect = pygame.Rect(47, 653, 82, 82)
        self.bottom_button_rects: list[pygame.Rect] = []
        self.star_points = [
            (64, 34, 2), (138, 85, 2), (240, 52, 3), (318, 92, 2), (420, 46, 2),
            (575, 78, 3), (650, 38, 2), (755, 72, 2), (890, 48, 3), (1012, 86, 2), (1156, 52, 2),
        ]

        # interactive rects for settings panel
        self.settings_panel_rect = pygame.Rect(0, 0, 0, 0)
        self.settings_close_rect = pygame.Rect(0, 0, 0, 0)
        self.settings_save_rect = pygame.Rect(0, 0, 0, 0)
        self.lang_left_rect = pygame.Rect(0, 0, 0, 0)
        self.lang_right_rect = pygame.Rect(0, 0, 0, 0)
        self.slider_rects: dict[str, pygame.Rect] = {}

    def update(self, dt: float) -> None:
        self.time += dt
        if self.save_flash_timer > 0:
            self.save_flash_timer = max(0.0, self.save_flash_timer - dt)

    def is_start_clicked(self, pos: tuple[int, int]) -> bool:
        return (not self.settings_open) and self.start_button_rect.collidepoint(pos)

    def _apply_preview_language(self) -> None:
        self.localizer.set_language(str(self.preview_state.get("language", self.settings.language)))

    def _reset_preview(self) -> None:
        self.preview_state = dict(self.settings.data)
        self._apply_preview_language()

    def open_settings(self) -> None:
        self.settings_open = True
        self.dragging_slider = None
        self._reset_preview()

    def close_settings(self, *, discard_changes: bool = True) -> None:
        if discard_changes:
            self.localizer.set_language(self.settings.language)
        self.settings_open = False
        self.dragging_slider = None

    def save_settings(self) -> None:
        self.settings.data = dict(self.preview_state)
        self.settings._sanitize()
        self.settings.apply_audio()
        self.settings.save()
        self.localizer.set_language(self.settings.language)
        self.save_flash_timer = 1.8
        self.close_settings(discard_changes=False)

    def _draw_static_object(self, surface: pygame.Surface, image: pygame.Surface, foot: tuple[int, int], shadow_w: int, shadow_h: int = 16) -> None:
        draw_shadow(surface, (foot[0], foot[1] - 5), shadow_w, shadow_h)
        surface.blit(image, image.get_rect(midbottom=foot))

    def _current_language_index(self) -> int:
        language = str(self.preview_state.get("language", self.settings.language))
        return LANGUAGE_ORDER.index(language if language in LANGUAGE_ORDER else self.settings.language)

    def _set_preview_language(self, step: int) -> None:
        idx = (self._current_language_index() + step) % len(LANGUAGE_ORDER)
        self.preview_state["language"] = LANGUAGE_ORDER[idx]
        self._apply_preview_language()

    def _preview_volume(self, key: str) -> float:
        return float(self.preview_state.get(key, self.settings.DEFAULTS[key]))

    def _update_slider_from_mouse(self, name: str, mouse_x: int) -> None:
        track = self.slider_rects.get(name)
        if not track:
            return
        ratio = max(0.0, min(1.0, (mouse_x - track.left) / max(1, track.width)))
        self.preview_state[name] = ratio
        if name in ("master_volume", "music_volume", "sfx_volume"):
            temp_master = float(self.preview_state.get("master_volume", self.settings.DEFAULTS["master_volume"]))
            temp_music = float(self.preview_state.get("music_volume", self.settings.DEFAULTS["music_volume"]))
            try:
                if pygame.mixer.get_init():
                    pygame.mixer.music.set_volume(temp_master * temp_music)
            except Exception:
                pass

    def handle_event(self, event: pygame.event.Event) -> str | None:
        if event.type == pygame.KEYDOWN and self.settings_open and event.key == pygame.K_ESCAPE:
            self.close_settings(discard_changes=True)
            return "handled"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.settings_open:
                if self.settings_close_rect.collidepoint(pos):
                    self.close_settings(discard_changes=True)
                    return "handled"
                if self.settings_save_rect.collidepoint(pos):
                    self.save_settings()
                    return "handled"
                if self.lang_left_rect.collidepoint(pos):
                    self._set_preview_language(-1)
                    return "handled"
                if self.lang_right_rect.collidepoint(pos):
                    self._set_preview_language(1)
                    return "handled"
                for name, rect in self.slider_rects.items():
                    knob = pygame.Rect(0, 0, 28, 28)
                    volume = self._preview_volume(name)
                    knob.center = (rect.left + int(rect.width * volume), rect.centery)
                    if rect.inflate(0, 20).collidepoint(pos) or knob.inflate(8, 8).collidepoint(pos):
                        self.dragging_slider = name
                        self._update_slider_from_mouse(name, pos[0])
                        return "handled"
                if not self.settings_panel_rect.collidepoint(pos):
                    self.close_settings(discard_changes=True)
                return "handled"

            if self.settings_button_rect.collidepoint(pos):
                self.open_settings()
                return "handled"
            if self.start_button_rect.collidepoint(pos):
                return "start"

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging_slider = None

        if event.type == pygame.MOUSEMOTION and self.dragging_slider and getattr(event, "buttons", (0, 0, 0))[0]:
            self._update_slider_from_mouse(self.dragging_slider, event.pos[0])
            return "handled"

        return None

    def _draw_base_menu(self, surface: pygame.Surface) -> None:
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
        fire_glow = pygame.Surface((120, 120), pygame.SRCALPHA)
        pygame.draw.circle(fire_glow, (255, 171, 60, 28), (60, 60), 40)
        surface.blit(fire_glow, fire_glow.get_rect(center=(110, 548)))
        draw_shadow(surface, (110, 580), 30, 9)
        surface.blit(fire, fire.get_rect(center=(110, 548)))

        hero = self.hero_frames[int(self.time * 8) % len(self.hero_frames)]
        draw_shadow(surface, (center_x, 396), 40, 12)
        surface.blit(hero, hero.get_rect(center=(center_x, 354)))
        surface.blit(self.crate_gold, self.crate_gold.get_rect(center=(1086, 514)))

        draw_night_overlay(surface, 124)

        title_tiny = outlined_text(ui_font(46, True), "TINY", TEXT_GOLD, TEXT_DARK, 3)
        title_swords = outlined_text(ui_font(80, True), "SWORDS", TEXT_BLUE, TEXT_DARK, 4)
        surface.blit(self.avatar, self.avatar.get_rect(center=(center_x, 64)))
        surface.blit(title_tiny, title_tiny.get_rect(center=(center_x, 82)))
        surface.blit(title_swords, title_swords.get_rect(center=(center_x, 132)))

        arena_ribbon = pygame.Rect(0, 0, 206, 44)
        arena_ribbon.center = (center_x, 194)
        pygame.draw.rect(surface, (63, 96, 140), arena_ribbon, border_radius=14)
        pygame.draw.rect(surface, (200, 169, 107), arena_ribbon, 3, border_radius=14)
        arena_txt = outlined_text(ui_font(30, True), "ARENA", TEXT_GOLD, TEXT_DARK, 2)
        surface.blit(arena_txt, arena_txt.get_rect(center=arena_ribbon.center))

        panel_rect = pygame.Rect(0, 0, 620, 208)
        panel_rect.center = (center_x, 492)
        pygame.draw.rect(surface, (58, 33, 20), panel_rect.move(0, 6), border_radius=22)
        pygame.draw.rect(surface, (236, 221, 188), panel_rect, border_radius=22)
        pygame.draw.rect(surface, (104, 82, 58), panel_rect, 4, border_radius=22)

        lines = [
            self.localizer.text("menu_enter_start"),
            self.localizer.text("menu_move"),
            self.localizer.text("menu_attack"),
            self.localizer.text("menu_collect"),
            self.localizer.text("menu_goal"),
        ]
        menu_font = ui_font(20)
        for idx, line in enumerate(lines):
            text_img = menu_font.render(line, True, TEXT_BROWN)
            y = panel_rect.top + 28 + idx * 31
            surface.blit(text_img, text_img.get_rect(center=(center_x, y)))

        button_rect = pygame.Rect(0, 0, 260, 68)
        button_rect.center = (center_x, 662)
        self.start_button_rect = button_rect.inflate(-8, -8)
        pygame.draw.rect(surface, (66, 126, 180), button_rect, border_radius=18)
        pygame.draw.rect(surface, (33, 64, 98), button_rect, 4, border_radius=18)
        pygame.draw.rect(surface, (97, 163, 222), button_rect.inflate(-14, -14), border_radius=14)
        start_text = outlined_text(ui_font(34, True), self.localizer.text("start"), WHITE, (33, 51, 77), 2)
        surface.blit(start_text, start_text.get_rect(center=button_rect.center))

        bottom_specs = [
            (88, 694, self.gear_icon),
            (176, 694, self.trophy_icon),
            (1102, 694, self.stats_icon),
            (1190, 694, self.help_icon),
        ]
        self.bottom_button_rects = []
        for i, (x, y, icon) in enumerate(bottom_specs):
            btn_rect = self.small_button.get_rect(center=(x, y))
            self.bottom_button_rects.append(btn_rect)
            surface.blit(self.small_button, btn_rect)
            surface.blit(icon, icon.get_rect(center=btn_rect.center))
            if i == 0:
                self.settings_button_rect = btn_rect

        if self.save_flash_timer > 0:
            flash_rect = pygame.Rect(0, 0, 240, 40)
            flash_rect.midtop = (center_x, 220)
            overlay = pygame.Surface(flash_rect.size, pygame.SRCALPHA)
            pygame.draw.rect(overlay, (17, 38, 20, 180), overlay.get_rect(), border_radius=12)
            surface.blit(overlay, flash_rect)
            txt = ui_font(24, True).render(self.localizer.text("saved"), True, (221, 247, 198))
            surface.blit(txt, txt.get_rect(center=flash_rect.center))

    def _draw_panel_frame(self, surface: pygame.Surface, outer: pygame.Rect) -> None:
        pygame.draw.rect(surface, STONE_LIGHT, outer, border_radius=20)
        pygame.draw.rect(surface, STONE_DARK, outer, 6, border_radius=20)
        for corner in [outer.topleft, outer.topright, outer.bottomleft, outer.bottomright]:
            pygame.draw.circle(surface, STONE_LIGHT, corner, 18)
            pygame.draw.circle(surface, STONE_DARK, corner, 18, 4)

    def _draw_square_icon(self, surface: pygame.Surface, rect: pygame.Rect, kind: str) -> None:
        pygame.draw.rect(surface, BLUE_BTN, rect, border_radius=10)
        pygame.draw.rect(surface, (206, 179, 134), rect, 3, border_radius=10)
        c = rect.center
        if kind == "globe":
            pygame.draw.circle(surface, (216, 214, 140), c, 14)
            pygame.draw.ellipse(surface, (62, 113, 169), (c[0] - 12, c[1] - 9, 24, 18), 2)
            pygame.draw.line(surface, (62, 113, 169), (c[0], c[1] - 13), (c[0], c[1] + 13), 2)
            pygame.draw.line(surface, (62, 113, 169), (c[0] - 13, c[1]), (c[0] + 13, c[1]), 2)
        elif kind == "speaker":
            poly = [(rect.left + 14, c[1] - 8), (rect.left + 25, c[1] - 8), (rect.left + 36, c[1] - 16), (rect.left + 36, c[1] + 16), (rect.left + 25, c[1] + 8), (rect.left + 14, c[1] + 8)]
            pygame.draw.polygon(surface, WHITE, poly)
            pygame.draw.arc(surface, WHITE, (rect.left + 29, c[1] - 11, 16, 22), -0.8, 0.8, 2)
            pygame.draw.arc(surface, WHITE, (rect.left + 31, c[1] - 16, 24, 32), -0.8, 0.8, 2)
        elif kind == "music":
            pygame.draw.line(surface, WHITE, (c[0] - 3, c[1] - 14), (c[0] - 3, c[1] + 8), 3)
            pygame.draw.line(surface, WHITE, (c[0] + 12, c[1] - 16), (c[0] + 12, c[1] + 6), 3)
            pygame.draw.line(surface, WHITE, (c[0] - 3, c[1] - 14), (c[0] + 12, c[1] - 16), 3)
            pygame.draw.circle(surface, WHITE, (c[0] - 7, c[1] + 12), 6)
            pygame.draw.circle(surface, WHITE, (c[0] + 7, c[1] + 10), 6)
        else:
            points = [(c[0], c[1] - 14), (c[0] + 5, c[1] - 5), (c[0] + 14, c[1] - 3), (c[0] + 7, c[1] + 4), (c[0] + 10, c[1] + 14), (c[0], c[1] + 8), (c[0] - 10, c[1] + 14), (c[0] - 7, c[1] + 4), (c[0] - 14, c[1] - 3), (c[0] - 5, c[1] - 5)]
            pygame.draw.polygon(surface, WHITE, points)

    def _draw_arrow_button(self, surface: pygame.Surface, rect: pygame.Rect, direction: str) -> None:
        pygame.draw.rect(surface, BLUE_BTN, rect, border_radius=10)
        pygame.draw.rect(surface, (206, 179, 134), rect, 3, border_radius=10)
        if direction == "left":
            points = [(rect.centerx + 7, rect.centery - 12), (rect.centerx - 7, rect.centery), (rect.centerx + 7, rect.centery + 12)]
        else:
            points = [(rect.centerx - 7, rect.centery - 12), (rect.centerx + 7, rect.centery), (rect.centerx - 7, rect.centery + 12)]
        pygame.draw.polygon(surface, WHITE, points)

    def _draw_save_button(self, surface: pygame.Surface, rect: pygame.Rect) -> None:
        pygame.draw.rect(surface, SAVE_BLUE, rect, border_radius=14)
        pygame.draw.rect(surface, (33, 64, 98), rect, 4, border_radius=14)
        pygame.draw.rect(surface, SAVE_BLUE_INNER, rect.inflate(-14, -12), border_radius=10)
        txt = outlined_text(ui_font(30, True), self.localizer.text("save"), WHITE, (33, 51, 77), 2)
        surface.blit(txt, txt.get_rect(center=rect.center))

    def _draw_close_button(self, surface: pygame.Surface, rect: pygame.Rect) -> None:
        pygame.draw.rect(surface, RED_BTN, rect, border_radius=10)
        pygame.draw.rect(surface, (252, 224, 192), rect, 3, border_radius=10)
        cross = outlined_text(ui_font(28, True), "×", WHITE, (108, 45, 39), 1)
        surface.blit(cross, cross.get_rect(center=rect.center))

    def _draw_settings_panel(self, surface: pygame.Surface) -> None:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        panel = pygame.Rect(0, 0, 940, 674)
        panel.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 34)
        outer = panel.inflate(36, 32)
        self.settings_panel_rect = outer

        self._draw_panel_frame(surface, outer)
        pygame.draw.rect(surface, PAPER_BG, panel, border_radius=18)
        pygame.draw.rect(surface, ROW_BORDER, panel, 5, border_radius=18)

        title_rect = pygame.Rect(0, 0, 410, 70)
        title_rect.center = (panel.centerx, panel.top - 18)
        pygame.draw.rect(surface, (58, 103, 163), title_rect, border_radius=14)
        pygame.draw.rect(surface, (213, 179, 115), title_rect, 4, border_radius=14)
        title = outlined_text(ui_font(42, True), self.localizer.text("settings_title"), WHITE, (44, 59, 87), 2)
        surface.blit(title, title.get_rect(center=title_rect.center))

        self.settings_close_rect = pygame.Rect(panel.right + 14, panel.top - 10, 62, 62)
        self._draw_close_button(surface, self.settings_close_rect)

        row_left = panel.left + 42
        row_width = panel.width - 84
        rows = [
            pygame.Rect(row_left, panel.top + 82, row_width, 116),
            pygame.Rect(row_left, panel.top + 220, row_width, 108),
            pygame.Rect(row_left, panel.top + 346, row_width, 108),
            pygame.Rect(row_left, panel.top + 472, row_width, 108),
        ]
        for row in rows:
            pygame.draw.rect(surface, PAPER_ROW, row, border_radius=16)
            pygame.draw.rect(surface, ROW_BORDER, row, 3, border_radius=16)

        # language row
        lang_row = rows[0]
        icon_rect = pygame.Rect(lang_row.left + 18, lang_row.top + 33, 62, 62)
        self._draw_square_icon(surface, icon_rect, "globe")
        label = ui_font(26, True).render(self.localizer.text("language"), True, TEXT_BROWN)
        surface.blit(label, (lang_row.left + 106, lang_row.top + 48))

        self.lang_left_rect = pygame.Rect(lang_row.right - 372, lang_row.top + 36, 52, 52)
        lang_pill = pygame.Rect(lang_row.right - 312, lang_row.top + 30, 250, 62)
        self.lang_right_rect = pygame.Rect(lang_row.right - 52, lang_row.top + 36, 52, 52)
        self._draw_arrow_button(surface, self.lang_left_rect, "left")
        self._draw_arrow_button(surface, self.lang_right_rect, "right")
        pygame.draw.rect(surface, WOOD_DARK, lang_pill, border_radius=12)
        pygame.draw.rect(surface, WOOD_LIGHT, lang_pill, 3, border_radius=12)
        lang_name = self.localizer.language_name(str(self.preview_state.get("language", self.settings.language)))
        lang_img = ui_font(22, True).render(lang_name, True, WHITE)
        surface.blit(lang_img, lang_img.get_rect(center=lang_pill.center))

        # sliders
        config = [
            ("master_volume", self.localizer.text("game_volume"), rows[1], "speaker"),
            ("music_volume", self.localizer.text("music"), rows[2], "music"),
            ("sfx_volume", self.localizer.text("sound_effects"), rows[3], "spark"),
        ]
        self.slider_rects = {}
        for name, label_text, row, icon_kind in config:
            icon_rect = pygame.Rect(row.left + 18, row.top + 22, 62, 62)
            self._draw_square_icon(surface, icon_rect, icon_kind)
            txt = ui_font(26, True).render(label_text, True, TEXT_BROWN)
            surface.blit(txt, (row.left + 106, row.top + 35))

            track_bg = pygame.Rect(row.left + 360, row.top + 40, 360, 18)
            self.slider_rects[name] = track_bg
            bg_shell = track_bg.inflate(18, 10)
            pygame.draw.rect(surface, WOOD_DARK, bg_shell, border_radius=14)
            fill_width = max(14, int(track_bg.width * self._preview_volume(name)))
            pygame.draw.rect(surface, (99, 154, 214), (track_bg.left, track_bg.top, fill_width, track_bg.height), border_radius=9)
            pygame.draw.rect(surface, WOOD_DARK, track_bg, 3, border_radius=9)
            knob = pygame.Rect(0, 0, 30, 30)
            knob.center = (track_bg.left + int(track_bg.width * self._preview_volume(name)), track_bg.centery)
            pygame.draw.circle(surface, (225, 185, 79), knob.center, 15)
            pygame.draw.circle(surface, (132, 95, 37), knob.center, 15, 3)
            pct = ui_font(24, True).render(f"{int(round(self._preview_volume(name) * 100))}%", True, TEXT_BROWN)
            surface.blit(pct, pct.get_rect(midleft=(track_bg.right + 38, track_bg.centery)))

        self.settings_save_rect = pygame.Rect(0, 0, 220, 58)
        self.settings_save_rect.center = (panel.centerx, panel.bottom - 52)
        self._draw_save_button(surface, self.settings_save_rect)

    def draw(self, surface: pygame.Surface, title_font: pygame.font.Font, font: pygame.font.Font, small: pygame.font.Font) -> None:
        self._draw_base_menu(surface)
        if self.settings_open:
            self._draw_settings_panel(surface)


def draw_game_over(surface: pygame.Surface, title_font: pygame.font.Font, font: pygame.font.Font, score: int, wave: int, localizer: Localizer) -> None:
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((12, 16, 22, 168))
    surface.blit(overlay, (0, 0))

    card = pygame.Rect(0, 0, 500, 212)
    card.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    pygame.draw.rect(surface, (44, 54, 74), card, border_radius=22)
    pygame.draw.rect(surface, (221, 211, 174), card, 4, border_radius=22)

    title = ui_font(44, True).render(localizer.text("game_over"), True, RED)
    surface.blit(title, title.get_rect(center=(card.centerx, card.top + 48)))

    info_text = f"{localizer.text('score')}: {score}   |   {localizer.text('wave')}: {wave}"
    info = ui_font(28, True).render(info_text, True, GOLD)
    surface.blit(info, info.get_rect(center=(card.centerx, card.top + 104)))

    hint = ui_font(22).render(localizer.text("game_over_hint"), True, WHITE)
    surface.blit(hint, hint.get_rect(center=(card.centerx, card.top + 156)))


def draw_pause(surface: pygame.Surface, font: pygame.font.Font, localizer: Localizer) -> None:
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 118))
    surface.blit(overlay, (0, 0))

    card = pygame.Rect(0, 0, 390, 170)
    card.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    pygame.draw.rect(surface, (44, 54, 74), card, border_radius=20)
    pygame.draw.rect(surface, (221, 211, 174), card, 4, border_radius=20)

    title = ui_font(38, True).render(localizer.text("pause"), True, GOLD)
    surface.blit(title, title.get_rect(center=(card.centerx, card.top + 44)))

    hint1 = ui_font(22).render(localizer.text("pause_hint1"), True, WHITE)
    hint2 = ui_font(22).render(localizer.text("pause_hint2"), True, WHITE)
    surface.blit(hint1, hint1.get_rect(center=(card.centerx, card.top + 92)))
    surface.blit(hint2, hint2.get_rect(center=(card.centerx, card.top + 120)))
