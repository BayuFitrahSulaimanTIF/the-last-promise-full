from __future__ import annotations

import pygame

from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, PANEL, WHITE, GOLD, RED
from src.core.assets import Assets


def surface_visible_rect(image: pygame.Surface) -> pygame.Rect:
    try:
        rect = image.get_bounding_rect(1)
    except TypeError:
        rect = image.get_bounding_rect()
    return rect if rect.width > 0 and rect.height > 0 else image.get_rect()


def rect_for_visible_bottom(image: pygame.Surface, feet: tuple[float, float]) -> pygame.Rect:
    visible = surface_visible_rect(image)
    bottom_padding = image.get_height() - visible.bottom
    rect = image.get_rect()
    rect.midbottom = (round(feet[0]), round(feet[1] + bottom_padding))
    return rect


def blit_at_feet(surface: pygame.Surface, image: pygame.Surface, feet: tuple[float, float]) -> pygame.Rect:
    rect = rect_for_visible_bottom(image, feet)
    surface.blit(image, rect)
    return rect


def draw_shadow(surface: pygame.Surface, center: tuple[int, int], w: int, h: int = 12, alpha: int = 55) -> None:
    img = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(img, (0, 0, 0, alpha), img.get_rect())
    surface.blit(img, img.get_rect(center=center))


def draw_text_center(
    surface: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    center: tuple[int, int],
    color: tuple[int, int, int],
    *,
    shadow: bool = True,
    shadow_color: tuple[int, int, int] = (35, 25, 18),
) -> pygame.Rect:
    if shadow:
        sh = font.render(text, True, shadow_color)
        surface.blit(sh, sh.get_rect(center=(center[0] + 3, center[1] + 3)))
    img = font.render(text, True, color)
    rect = img.get_rect(center=center)
    surface.blit(img, rect)
    return rect


def make_nine_slice(assets: Assets, path: str, size: tuple[int, int], *, cell: int = 64, corner: int = 48) -> pygame.Surface:
    """Membangun panel/button dari atlas UI 3x3 milik Tiny Swords."""
    w, h = size
    corner = min(corner, w // 2, h // 2)
    out = pygame.Surface(size, pygame.SRCALPHA)
    xs = [0, 128, 256]
    ys = [0, 128, 256]
    pieces = [[assets.crop(path, (xs[col], ys[row], cell, cell)) for col in range(3)] for row in range(3)]

    # corners
    out.blit(pygame.transform.smoothscale(pieces[0][0], (corner, corner)), (0, 0))
    out.blit(pygame.transform.smoothscale(pieces[0][2], (corner, corner)), (w - corner, 0))
    out.blit(pygame.transform.smoothscale(pieces[2][0], (corner, corner)), (0, h - corner))
    out.blit(pygame.transform.smoothscale(pieces[2][2], (corner, corner)), (w - corner, h - corner))

    # edges + center
    out.blit(pygame.transform.smoothscale(pieces[0][1], (w - 2 * corner, corner)), (corner, 0))
    out.blit(pygame.transform.smoothscale(pieces[2][1], (w - 2 * corner, corner)), (corner, h - corner))
    out.blit(pygame.transform.smoothscale(pieces[1][0], (corner, h - 2 * corner)), (0, corner))
    out.blit(pygame.transform.smoothscale(pieces[1][2], (corner, h - 2 * corner)), (w - corner, corner))
    out.blit(pygame.transform.smoothscale(pieces[1][1], (w - 2 * corner, h - 2 * corner)), (corner, corner))
    return out


class MenuView:
    def __init__(self, assets: Assets) -> None:
        self.assets = assets
        self.time = 0.0
        self.tile_choices = [
            assets.crop("Terrain/Tileset/Tilemap_color1.png", (64, 64, 64, 64)),
            assets.crop("Terrain/Tileset/Tilemap_color1.png", (64, 128, 64, 64)),
            assets.crop("Terrain/Tileset/Tilemap_color1.png", (128, 64, 64, 64)),
            assets.crop("Terrain/Tileset/Tilemap_color1.png", (384, 128, 64, 64)),
        ]
        self.menu_tiles: list[tuple[pygame.Surface, pygame.Rect]] = []
        for y in range(0, SCREEN_HEIGHT, 64):
            for x in range(0, SCREEN_WIDTH, 64):
                idx = (x // 64 + y // 64 * 3) % len(self.tile_choices)
                img = self.tile_choices[idx]
                self.menu_tiles.append((img, img.get_rect(topleft=(x, y))))

        self.castle = assets.scaled("Buildings/Blue Buildings/Castle.png", (230, 184))
        self.red_castle = assets.scaled("Buildings/Red Buildings/Castle.png", (170, 136))
        self.barracks = assets.scaled("Buildings/Blue Buildings/Barracks.png", (125, 166))
        self.hero_frames = assets.frames("Units/Blue Units/Warrior/Warrior_Idle.png", (192, 192), scale=0.86)
        self.enemy_frames = assets.frames("Units/Red Units/Warrior/Warrior_Idle.png", (192, 192), scale=0.76)
        self.paper_panel = make_nine_slice(assets, "UI Elements/UI Elements/Papers/RegularPaper.png", (610, 220), corner=54)
        self.start_button = make_nine_slice(assets, "UI Elements/UI Elements/Buttons/BigBlueButton_Regular.png", (330, 76), corner=38)
        self.clouds = [
            assets.scaled("Terrain/Decorations/Clouds/Clouds_01.png", (164, 72)),
            assets.scaled("Terrain/Decorations/Clouds/Clouds_04.png", (150, 68)),
            assets.scaled("Terrain/Decorations/Clouds/Clouds_06.png", (138, 62)),
        ]
        self.tree_sets = [
            assets.frames("Terrain/Resources/Wood/Trees/Tree1.png", (256, 256), scale=0.58, count=6),
            assets.frames("Terrain/Resources/Wood/Trees/Tree2.png", (256, 256), scale=0.60, count=6),
            assets.frames("Terrain/Resources/Wood/Trees/Tree3.png", (256, 256), scale=0.56, count=6),
            assets.frames("Terrain/Resources/Wood/Trees/Tree4.png", (256, 256), scale=0.58, count=6),
        ]
        self.bush_sets = [
            assets.frames("Terrain/Decorations/Bushes/Bushe1.png", (128, 128), scale=1.25, count=8),
            assets.frames("Terrain/Decorations/Bushes/Bushe3.png", (128, 128), scale=1.18, count=8),
        ]
        self.rocks = [
            assets.scaled("Terrain/Decorations/Rocks/Rock1.png", (72, 72)),
            assets.scaled("Terrain/Decorations/Rocks/Rock2.png", (78, 78)),
            assets.scaled("Terrain/Decorations/Rocks/Rock4.png", (68, 68)),
        ]
        self.gold = assets.scaled("Terrain/Resources/Gold/Gold Resource/Gold_Resource.png", (54, 54))
        self.wood = assets.scaled("Terrain/Resources/Wood/Wood Resource/Wood Resource.png", (62, 62))

    def update(self, dt: float) -> None:
        self.time += dt

    def draw_static_scenery(self, surface: pygame.Surface) -> None:
        for img, rect in self.menu_tiles:
            surface.blit(img, rect)

        # Awan statis agar menu tidak terlihat bug bergerak.
        for cloud, pos in zip(self.clouds, [(50, 32), (720, 48), (430, 75)]):
            surface.blit(cloud, cloud.get_rect(topleft=pos))

        # Pohon statis di tepi map. Frame boleh berubah pelan, tetapi posisinya tidak bergerak.
        tree_feet = [(70, 220), (150, 250), (900, 230), (980, 260), (95, 620), (210, 610), (835, 616), (940, 620)]
        for i, feet in enumerate(tree_feet):
            frames = self.tree_sets[i % len(self.tree_sets)]
            tree = frames[int((self.time * 2.2 + i) % len(frames))]
            draw_shadow(surface, feet, 56, 13, 46)
            blit_at_feet(surface, tree, feet)

        for rock, feet in zip(self.rocks, [(325, 610), (710, 602), (575, 580)]):
            draw_shadow(surface, feet, 42, 10, 42)
            blit_at_feet(surface, rock, feet)
        for bush_i, feet in enumerate([(280, 580), (770, 565), (500, 255)]):
            frames = self.bush_sets[bush_i % len(self.bush_sets)]
            bush = frames[int((self.time * 2.6 + bush_i) % len(frames))]
            draw_shadow(surface, feet, 74, 12, 44)
            blit_at_feet(surface, bush, feet)

        draw_shadow(surface, (160, 320), 130, 17, 50)
        blit_at_feet(surface, self.castle, (160, 320))
        draw_shadow(surface, (865, 320), 110, 16, 50)
        blit_at_feet(surface, self.red_castle, (865, 320))
        draw_shadow(surface, (295, 350), 90, 14, 46)
        blit_at_feet(surface, self.barracks, (295, 350))

        draw_shadow(surface, (370, 365), 42, 10, 45)
        blit_at_feet(surface, self.gold, (370, 365))
        draw_shadow(surface, (775, 365), 46, 10, 45)
        blit_at_feet(surface, self.wood, (775, 365))

    def draw(self, surface: pygame.Surface, title_font: pygame.font.Font, font: pygame.font.Font, small: pygame.font.Font) -> None:
        self.draw_static_scenery(surface)

        # Hero dan musuh sebagai preview gameplay.
        hero = self.hero_frames[int(self.time * 8) % len(self.hero_frames)]
        enemy = pygame.transform.flip(self.enemy_frames[int(self.time * 8) % len(self.enemy_frames)], True, False)
        draw_shadow(surface, (430, 348), 48, 13, 56)
        blit_at_feet(surface, hero, (430, 348))
        draw_shadow(surface, (596, 348), 46, 13, 56)
        blit_at_feet(surface, enemy, (596, 348))

        # Title ala game menu, dipisahkan dari paper agar tidak menutupi tombol.
        draw_text_center(surface, title_font, "TINY SWORDS", (SCREEN_WIDTH // 2, 135), (232, 243, 250), shadow=True)
        draw_text_center(surface, font, "ARENA", (SCREEN_WIDTH // 2, 188), GOLD, shadow=True)

        panel_rect = self.paper_panel.get_rect(center=(SCREEN_WIDTH // 2, 445))
        surface.blit(self.paper_panel, panel_rect)
        draw_text_center(surface, font, "Collision Cover + OOP Edition", (SCREEN_WIDTH // 2, panel_rect.top + 48), (88, 66, 44), shadow=False)

        tips = [
            "ENTER / SPACE untuk mulai",
            "WASD / Arrow: bergerak",
            "SPACE / Klik kiri: serang",
            "Semak menjadi cover, objek solid tidak bisa ditembus",
        ]
        for idx, tip in enumerate(tips):
            color = (52, 43, 34) if idx else (50, 75, 90)
            fnt = font if idx == 0 else small
            draw_text_center(surface, fnt, tip, (SCREEN_WIDTH // 2, panel_rect.top + 90 + idx * 26), color, shadow=False)

        button_rect = self.start_button.get_rect(center=(SCREEN_WIDTH // 2, 572))
        surface.blit(self.start_button, button_rect)
        draw_text_center(surface, title_font, "Mulai", button_rect.center, WHITE, shadow=True)


def draw_game_over(surface: pygame.Surface, title_font: pygame.font.Font, font: pygame.font.Font, score: int, wave: int) -> None:
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((12, 16, 22, 176))
    surface.blit(overlay, (0, 0))
    card = pygame.Rect(0, 0, 520, 250)
    card.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    pygame.draw.rect(surface, PANEL, card, border_radius=24)
    pygame.draw.rect(surface, (255, 255, 255), card, 2, border_radius=24)
    title = title_font.render("GAME OVER", True, RED)
    surface.blit(title, title.get_rect(center=(card.centerx, card.top + 58)))
    info = font.render(f"Score: {score}   |   Wave: {wave}", True, GOLD)
    surface.blit(info, info.get_rect(center=(card.centerx, card.top + 118)))
    hint = font.render("Tekan R untuk restart atau ESC untuk menu", True, WHITE)
    surface.blit(hint, hint.get_rect(center=(card.centerx, card.top + 178)))


def draw_pause(surface: pygame.Surface, font: pygame.font.Font) -> None:
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 110))
    surface.blit(overlay, (0, 0))
    txt = font.render("PAUSE - tekan P untuk lanjut", True, WHITE)
    surface.blit(txt, txt.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
