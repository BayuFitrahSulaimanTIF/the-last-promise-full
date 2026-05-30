from __future__ import annotations

import pygame

from src.config import FPS, SCREEN_WIDTH, SCREEN_HEIGHT, TITLE
from src.core.assets import Assets
from src.localization import Localizer
from src.settings import SettingsManager
from src.ui import MenuView, draw_game_over, draw_pause
from src.world import World


class Game:
    def __init__(self) -> None:
        pygame.init()
        try:
            pygame.mixer.init()
        except Exception:
            pass
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()

        self.settings = SettingsManager()
        self.localizer = Localizer(self.settings.language)
        self.settings.apply_audio()

        self.assets = Assets()
        self.menu = MenuView(self.assets, self.localizer, self.settings)
        self.world: World | None = None
        self.state = "menu"
        self.paused = False
        self.title_font = pygame.font.Font(None, 58)
        self.font = pygame.font.Font(None, 28)
        self.small = pygame.font.Font(None, 22)
        self.running = True

    def start_game(self) -> None:
        self.world = World(self.assets, self.localizer)
        self.state = "play"
        self.paused = False

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                continue

            if self.state == "menu":
                action = self.menu.handle_event(event)
                if action == "start":
                    self.start_game()
                    continue
                if action == "handled":
                    continue

                if event.type == pygame.KEYDOWN and not self.menu.settings_open:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.start_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False

            elif self.state == "play" and self.world:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.state = "menu"
                        self.paused = False
                    elif event.key == pygame.K_p and not self.world.game_over:
                        self.paused = not self.paused
                    elif event.key == pygame.K_r and self.world.game_over:
                        self.start_game()
                    elif event.key == pygame.K_SPACE and not self.paused and not self.world.game_over:
                        if self.world.player.start_attack():
                            self.world.player_attack()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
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
                draw_pause(self.screen, self.font, self.localizer)
            if self.world.game_over:
                draw_game_over(self.screen, self.title_font, self.font, self.world.score, self.world.wave, self.localizer)
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()
        self.settings.save()
        pygame.quit()
