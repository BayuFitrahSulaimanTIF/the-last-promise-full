from __future__ import annotations

import pygame

from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_TOP, PANEL, WHITE, GOLD, RED, GREEN
from src.core.assets import Assets
from src.entities import trim_surface, draw_shadow


class MenuView:
    def __init__(self, assets: Assets) -> None:
        self.assets = assets
        self.time = 0.0
        self.water = assets.image("Terrain/Tileset/Water Background color.png")
        self.tile = assets.crop("Terrain/Tileset/Tilemap_color1.png", (64, 64, 64, 64))
        self.castle = trim_surface(assets.scaled("Buildings/Blue Buildings/Castle.png", (238, 190)))
        self.red_castle = trim_surface(assets.scaled("Buildings/Red Buildings/Castle.png", (172, 138)))
        self.hero_frames = assets.frames("Units/Blue Units/Warrior/Warrior_Idle.png", (192, 192), scale=0.82)
        self.enemy_frames = assets.frames("Units/Red Units/Warrior/Warrior_Idle.png", (192, 192), scale=0.72)
        self.tree_left = trim_surface(assets.frames("Terrain/Resources/Wood/Trees/Tree1.png", (192, 256), scale=0.55, count=1)[0])
        self.tree_right = trim_surface(assets.frames("Terrain/Resources/Wood/Trees/Tree2.png", (192, 256), scale=0.55, count=1)[0])
        self.rock = trim_surface(assets.scaled("Terrain/Decorations/Rocks/Rock2.png", (78, 78)))
        self.clouds = [
            trim_surface(assets.scaled("Terrain/Decorations/Clouds/Clouds_01.png", (184, 82))),
            trim_surface(assets.scaled("Terrain/Decorations/Clouds/Clouds_04.png", (174, 78))),
            trim_surface(assets.scaled("Terrain/Decorations/Clouds/Clouds_06.png", (160, 72))),
        ]

    def update(self, dt: float) -> None:
        self.time += dt

    def _draw_static_object(self, surface: pygame.Surface, image: pygame.Surface, foot: tuple[int, int], shadow_w: int) -> None:
        draw_shadow(surface, (foot[0], foot[1] - 5), shadow_w, 16)
        surface.blit(image, image.get_rect(midbottom=foot))

    def draw(self, surface: pygame.Surface, title_font: pygame.font.Font, font: pygame.font.Font, small: pygame.font.Font) -> None:
        for y in range(0, SCREEN_HEIGHT, 64):
            for x in range(0, SCREEN_WIDTH, 64):
                surface.blit(self.tile if y > GROUND_TOP else self.water, (x, y))

        for i, cloud in enumerate(self.clouds):
            x = (i * 420 + self.time * (14 + i * 3)) % (SCREEN_WIDTH + 240) - 170
            y = 34 + i * 24
            surface.blit(cloud, (x, y))

        center_x = SCREEN_WIDTH // 2
        self._draw_static_object(surface, self.castle, (center_x, 305), 150)
        self._draw_static_object(surface, self.red_castle, (center_x + 250, 320), 110)
        self._draw_static_object(surface, self.tree_left, (center_x - 360, 338), 62)
        self._draw_static_object(surface, self.tree_right, (center_x + 405, 350), 62)
        self._draw_static_object(surface, self.rock, (center_x - 250, 360), 62)

        hero = self.hero_frames[int(self.time * 8) % len(self.hero_frames)]
        enemy = pygame.transform.flip(self.enemy_frames[int(self.time * 8) % len(self.enemy_frames)], True, False)
        draw_shadow(surface, (center_x - 210, 340), 48, 14)
        draw_shadow(surface, (center_x + 210, 345), 48, 14)
        surface.blit(hero, hero.get_rect(center=(center_x - 210, 292)))
        surface.blit(enemy, enemy.get_rect(center=(center_x + 210, 302)))

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        panel = pygame.Rect(0, 0, 620, 268)
        panel.center = (center_x, 520)
        pygame.draw.rect(overlay, (247, 229, 180, 232), panel, border_radius=28)
        pygame.draw.rect(overlay, (74, 54, 34, 180), panel, 4, border_radius=28)
        surface.blit(overlay, (0, 0))

        title = title_font.render("THE LAST PROMISE", True, (58, 43, 31))
        surface.blit(title, title.get_rect(center=(center_x, panel.top + 55)))
        sub = font.render("Dungeon Adventure", True, (106, 74, 42))
        surface.blit(sub, sub.get_rect(center=(center_x, panel.top + 100)))

        button_rect = pygame.Rect(0, 0, 286, 64)
        button_rect.center = (center_x, panel.top + 155)
        pygame.draw.rect(surface, (62, 142, 183), button_rect, border_radius=18)
        pygame.draw.rect(surface, (31, 78, 104), button_rect, 4, border_radius=18)
        pygame.draw.rect(surface, (255, 255, 255), button_rect.inflate(-10, -10), 2, border_radius=14)
        start = font.render("MULAI", True, WHITE)
        surface.blit(start, start.get_rect(center=button_rect.center))

        tips = ["Serang musuh dan dapatkan poin tertinggi", "Kalahkan gelombang musuh yang datang", "Upgrade senjata dan pertahananmu", "Bertahan selama mungkin!"]
        for idx, tip in enumerate(tips):
            txt = small.render(tip, True, (58, 50, 42))
            surface.blit(txt, txt.get_rect(center=(center_x, panel.top + 205 + idx * 22)))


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
