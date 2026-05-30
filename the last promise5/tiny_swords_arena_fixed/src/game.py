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
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.assets = Assets()
        self.menu = MenuView(self.assets)
        self.world: World | None = None
        self.state = "menu"
        self.paused = False
        self.title_font = pygame.font.SysFont("georgia", 56, bold=True)
        self.font = pygame.font.SysFont("georgia", 24, bold=False)
        self.small = pygame.font.SysFont("georgia", 18, bold=False)
        self.running = True

    def start_game(self) -> None:
        self.world = World(self.assets)
        self.state = "play"
        self.paused = False

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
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
                    if self.menu.is_start_clicked(event.pos):
                        self.start_game()
                elif self.state == "play" and self.world:
                    if self.world.pause_button_rect.collidepoint(event.pos) and not self.world.game_over:
                        self.paused = not self.paused
                    elif not self.paused and not self.world.game_over:
                        if self.world.player.start_attack():
                            self.world.player_attack()

    def update(self, dt: float) -> None:
        if self.state == "menu":
            self.menu.update(dt)
        elif self.state == "play" and self.world and not self.paused:
            self.world.update(dt)

    def draw(self) -> None:
        if self.state == "menu":
            self.menu.draw(self.screen, self.title_font, self.font, self.small)
        elif self.state == "play" and self.world:
            self.world.draw(self.screen, self.small)
            self.world.draw_hud(self.screen, self.font, self.small)
            if self.paused:
                draw_pause(self.screen, self.font)
            if self.world.game_over:
                draw_game_over(self.screen, self.title_font, self.font, self.world.score, self.world.wave)
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
