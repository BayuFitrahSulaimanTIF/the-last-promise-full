from __future__ import annotations

import pygame

from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE
from src.core.assets import Assets
from src.world import World
from src.ui import MenuView, draw_game_over, draw_pause


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(TITLE)

        # RESIZABLE membuat tombol kotak/maximize di title bar Windows berfungsi.
        # Game tetap digambar di canvas virtual 1024x640, lalu di-scale sesuai ukuran window.
        self.window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
        self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
        self.clock = pygame.time.Clock()
        self.assets = Assets()
        self.menu = MenuView(self.assets)
        self.world: World | None = None
        self.state = "menu"
        self.paused = False
        self.title_font = pygame.font.Font(None, 74)
        self.font = pygame.font.Font(None, 32)
        self.small = pygame.font.Font(None, 23)
        self.running = True

    def start_game(self) -> None:
        self.world = World(self.assets)
        self.state = "play"
        self.paused = False

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.VIDEORESIZE:
                # Pastikan window tidak terlalu kecil agar UI masih bisa dibaca.
                w = max(640, event.w)
                h = max(400, event.h)
                self.window = pygame.display.set_mode((w, h), pygame.RESIZABLE)
            elif event.type == pygame.KEYDOWN:
                if self.state == "menu":
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.start_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                elif self.state == "play" and self.world:
                    if event.key == pygame.K_ESCAPE:
                        self.state = "menu"
                    elif event.key == pygame.K_p:
                        self.paused = not self.paused
                    elif event.key == pygame.K_r and self.world.game_over:
                        self.start_game()
                    elif event.key == pygame.K_SPACE and not self.paused and not self.world.game_over:
                        if self.world.player.start_attack():
                            self.world.player_attack()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state == "menu":
                    self.start_game()
                elif self.state == "play" and self.world and not self.paused and not self.world.game_over:
                    if self.world.player.start_attack():
                        self.world.player_attack()

    def update(self, dt: float) -> None:
        if self.state == "menu":
            self.menu.update(dt)
        elif self.state == "play" and self.world and not self.paused:
            self.world.update(dt)

    def _present(self) -> None:
        win_w, win_h = self.window.get_size()
        scale = min(win_w / SCREEN_WIDTH, win_h / SCREEN_HEIGHT)
        draw_w = max(1, int(SCREEN_WIDTH * scale))
        draw_h = max(1, int(SCREEN_HEIGHT * scale))
        x = (win_w - draw_w) // 2
        y = (win_h - draw_h) // 2

        self.window.fill((12, 16, 22))
        scaled = pygame.transform.smoothscale(self.screen, (draw_w, draw_h))
        self.window.blit(scaled, (x, y))
        pygame.display.flip()

    def draw(self) -> None:
        self.screen.fill((0, 0, 0))
        if self.state == "menu":
            self.menu.draw(self.screen, self.title_font, self.font, self.small)
        elif self.state == "play" and self.world:
            self.world.draw(self.screen, self.small)
            self.world.draw_hud(self.screen, self.font, self.small)
            if self.paused:
                draw_pause(self.screen, self.font)
            if self.world.game_over:
                draw_game_over(self.screen, self.title_font, self.font, self.world.score, self.world.wave)
        self._present()

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
