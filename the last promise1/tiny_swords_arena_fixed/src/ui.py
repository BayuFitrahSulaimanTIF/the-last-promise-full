from __future__ import annotations

import math
import pygame

from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_TOP, PANEL, WHITE, GOLD, RED, GREEN
from src.core.assets import Assets


class MenuView:
    def __init__(self, assets: Assets) -> None:
        self.assets = assets
        self.time = 0.0
        self.water = assets.image("Terrain/Tileset/Water Background color.png")
        self.tile = assets.crop("Terrain/Tileset/Tilemap_color1.png", (64, 64, 64, 64))
        self.castle = assets.scaled("Buildings/Blue Buildings/Castle.png", (210, 168))
        self.red_castle = assets.scaled("Buildings/Red Buildings/Castle.png", (150, 120))
        self.hero_frames = assets.frames("Units/Blue Units/Warrior/Warrior_Idle.png", (192, 192), scale=0.82)
        self.enemy_frames = assets.frames("Units/Red Units/Warrior/Warrior_Idle.png", (192, 192), scale=0.72)
        self.paper = assets.scaled("UI Elements/UI Elements/Papers/RegularPaper.png", (440, 250))
        self.button = assets.scaled("UI Elements/UI Elements/Buttons/BigBlueButton_Regular.png", (236, 64))
        self.clouds = [
            assets.scaled("Terrain/Decorations/Clouds/Clouds_01.png", (184, 82)),
            assets.scaled("Terrain/Decorations/Clouds/Clouds_04.png", (174, 78)),
            assets.scaled("Terrain/Decorations/Clouds/Clouds_06.png", (160, 72)),
        ]
        self.menu_trees = [
            assets.frames("Terrain/Resources/Wood/Trees/Tree1.png", (256, 256), scale=0.48, count=6),
            assets.frames("Terrain/Resources/Wood/Trees/Tree2.png", (256, 256), scale=0.48, count=6),
            assets.frames("Terrain/Resources/Wood/Trees/Tree3.png", (256, 256), scale=0.48, count=6),
        ]

    def update(self, dt: float) -> None:
        self.time += dt

    def draw(self, surface: pygame.Surface, title_font: pygame.font.Font, font: pygame.font.Font, small: pygame.font.Font) -> None:
        for y in range(0, SCREEN_HEIGHT, 64):
            for x in range(0, SCREEN_WIDTH, 64):
                surface.blit(self.tile if y > GROUND_TOP else self.water, (x, y))
        for i, cloud in enumerate(self.clouds):
            # Awan bergerak dari kanan ke kiri agar arah geraknya sama dengan layer pohon.
            x = (SCREEN_WIDTH + 160 - (i * 315 + self.time * (18 + i * 4))) % (SCREEN_WIDTH + 240) - 180
            y = 32 + i * 22
            surface.blit(cloud, (x, y))

        for i in range(7):
            frames = self.menu_trees[i % len(self.menu_trees)]
            tree = frames[int((self.time * 3 + i) % len(frames))]
            x = (SCREEN_WIDTH + 120 - (i * 170 + self.time * (22 + i % 3 * 3))) % (SCREEN_WIDTH + 260) - 130
            y = 176 + (i % 2) * 14
            surface.blit(tree, tree.get_rect(center=(x, y)))

        surface.blit(self.castle, self.castle.get_rect(center=(SCREEN_WIDTH // 2, 190)))
        surface.blit(self.red_castle, self.red_castle.get_rect(center=(SCREEN_WIDTH // 2 + 220, 232)))

        hero = self.hero_frames[int(self.time * 8) % len(self.hero_frames)]
        enemy = pygame.transform.flip(self.enemy_frames[int(self.time * 8) % len(self.enemy_frames)], True, False)
        surface.blit(hero, hero.get_rect(center=(SCREEN_WIDTH // 2 - 185, 255)))
        surface.blit(enemy, enemy.get_rect(center=(SCREEN_WIDTH // 2 + 185, 265)))

        panel = self.paper.copy()
        panel.set_alpha(235)
        surface.blit(panel, panel.get_rect(center=(SCREEN_WIDTH // 2, 420)))
        title = title_font.render("Tiny Swords Arena", True, (65, 54, 45))
        surface.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 354)))
        sub = font.render("Fixed Asset Edition", True, (112, 77, 44))
        surface.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, 398)))
        button_rect = self.button.get_rect(center=(SCREEN_WIDTH // 2, 464))
        surface.blit(self.button, button_rect)
        start = font.render("ENTER / SPACE", True, WHITE)
        surface.blit(start, start.get_rect(center=button_rect.center))

        tips = ["WASD/Arrow: bergerak", "SPACE / Klik kiri: serang", "Ambil gold, wood, meat untuk score & HP"]
        for idx, tip in enumerate(tips):
            txt = small.render(tip, True, (58, 50, 42))
            surface.blit(txt, txt.get_rect(center=(SCREEN_WIDTH // 2, 515 + idx * 24)))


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
