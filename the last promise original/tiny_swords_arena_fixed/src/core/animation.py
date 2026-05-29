from __future__ import annotations

import pygame


class Animation:
    def __init__(self, frames: list[pygame.Surface], fps: float = 8, loop: bool = True) -> None:
        self.frames = frames or [pygame.Surface((1, 1), pygame.SRCALPHA)]
        self.fps = fps
        self.loop = loop
        self.time = 0.0
        self.index = 0
        self.done = False

    def copy(self) -> "Animation":
        return Animation(self.frames, self.fps, self.loop)

    def reset(self) -> None:
        self.time = 0.0
        self.index = 0
        self.done = False

    @property
    def current(self) -> pygame.Surface:
        return self.frames[min(self.index, len(self.frames) - 1)]

    def update(self, dt: float) -> pygame.Surface:
        if self.done or len(self.frames) <= 1:
            return self.current
        self.time += dt
        frame_time = 1.0 / max(1.0, self.fps)
        while self.time >= frame_time:
            self.time -= frame_time
            self.index += 1
            if self.index >= len(self.frames):
                if self.loop:
                    self.index = 0
                else:
                    self.index = len(self.frames) - 1
                    self.done = True
                    break
        return self.current
