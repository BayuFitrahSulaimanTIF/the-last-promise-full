from __future__ import annotations

from pathlib import Path
import pygame

from src.config import ASSET_DIR


class Assets:
    """Loader asset terpusat supaya semua gambar/spritesheet mudah dipakai."""

    def __init__(self) -> None:
        self._images: dict[str, pygame.Surface] = {}
        self._frames: dict[tuple, list[pygame.Surface]] = {}
        self._missing: set[str] = set()

    def path(self, relative_path: str) -> Path:
        return ASSET_DIR / relative_path

    def image(self, relative_path: str, *, alpha: bool = True) -> pygame.Surface:
        key = relative_path.replace("\\", "/")
        if key in self._images:
            return self._images[key]

        path = self.path(key)
        try:
            img = pygame.image.load(str(path))
            img = img.convert_alpha() if alpha else img.convert()
        except Exception as exc:  # fallback visual jika file benar-benar hilang/rusak
            if key not in self._missing:
                print(f"[ASSET WARNING] gagal load: {path} -> {exc}")
                self._missing.add(key)
            img = pygame.Surface((64, 64), pygame.SRCALPHA)
            img.fill((255, 0, 255, 190))
            pygame.draw.line(img, (20, 20, 20), (0, 0), (64, 64), 4)
            pygame.draw.line(img, (20, 20, 20), (64, 0), (0, 64), 4)
        self._images[key] = img
        return img

    def scaled(self, relative_path: str, size: tuple[int, int]) -> pygame.Surface:
        key = ("scaled", relative_path, size)
        cache_key = f"__scaled__/{relative_path}/{size}"
        if cache_key in self._images:
            return self._images[cache_key]
        img = pygame.transform.smoothscale(self.image(relative_path), size)
        self._images[cache_key] = img
        return img

    def crop(self, relative_path: str, rect: pygame.Rect | tuple[int, int, int, int], *, scale: float = 1.0) -> pygame.Surface:
        rect_tuple = tuple(rect) if not isinstance(rect, tuple) else rect
        key = ("crop", relative_path, rect_tuple, scale)
        if key in self._frames:
            return self._frames[key][0]
        sheet = self.image(relative_path)
        frame = pygame.Surface((rect_tuple[2], rect_tuple[3]), pygame.SRCALPHA)
        frame.blit(sheet, (0, 0), pygame.Rect(rect_tuple))
        if scale != 1.0:
            frame = pygame.transform.smoothscale(
                frame, (max(1, int(frame.get_width() * scale)), max(1, int(frame.get_height() * scale)))
            )
        self._frames[key] = [frame]
        return frame

    def frames(
        self,
        relative_path: str,
        frame_size: tuple[int, int] | None = None,
        *,
        scale: float = 1.0,
        count: int | None = None,
        row: int = 0,
    ) -> list[pygame.Surface]:
        key = (relative_path, frame_size, scale, count, row)
        if key in self._frames:
            return self._frames[key]

        sheet = self.image(relative_path)
        if frame_size is None:
            frame_size = (sheet.get_height(), sheet.get_height())
        fw, fh = frame_size
        if count is None:
            count = max(1, sheet.get_width() // fw)

        out: list[pygame.Surface] = []
        for i in range(count):
            frame = pygame.Surface((fw, fh), pygame.SRCALPHA)
            frame.blit(sheet, (0, 0), pygame.Rect(i * fw, row * fh, fw, fh))
            if scale != 1.0:
                frame = pygame.transform.smoothscale(
                    frame, (max(1, int(fw * scale)), max(1, int(fh * scale)))
                )
            out.append(frame)
        self._frames[key] = out
        return out
