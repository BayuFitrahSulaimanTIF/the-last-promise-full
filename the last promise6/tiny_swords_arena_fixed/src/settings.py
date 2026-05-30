from __future__ import annotations

import json
from pathlib import Path

import pygame

from src.config import ROOT_DIR
from src.localization import LANGUAGE_ORDER


class SettingsManager:
    DEFAULTS = {
        "language": "id",
        "master_volume": 0.8,
        "music_volume": 0.6,
        "sfx_volume": 0.9,
    }

    def __init__(self) -> None:
        self.path = ROOT_DIR / "game_settings.json"
        self.data = dict(self.DEFAULTS)
        self.load()

    def load(self) -> None:
        if not self.path.exists():
            return
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(payload, dict):
                self.data.update(payload)
        except Exception:
            pass
        self._sanitize()

    def _sanitize(self) -> None:
        if self.data.get("language") not in LANGUAGE_ORDER:
            self.data["language"] = self.DEFAULTS["language"]
        for key in ("master_volume", "music_volume", "sfx_volume"):
            try:
                self.data[key] = max(0.0, min(1.0, float(self.data.get(key, self.DEFAULTS[key]))))
            except Exception:
                self.data[key] = self.DEFAULTS[key]

    def save(self) -> None:
        self._sanitize()
        self.path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False), encoding="utf-8")

    @property
    def language(self) -> str:
        return self.data["language"]

    @language.setter
    def language(self, value: str) -> None:
        if value in LANGUAGE_ORDER:
            self.data["language"] = value

    def cycle_language(self, step: int) -> str:
        idx = LANGUAGE_ORDER.index(self.language)
        idx = (idx + step) % len(LANGUAGE_ORDER)
        self.language = LANGUAGE_ORDER[idx]
        self.save()
        return self.language

    def get_volume(self, key: str) -> float:
        return float(self.data.get(key, self.DEFAULTS[key]))

    def set_volume(self, key: str, value: float) -> None:
        self.data[key] = max(0.0, min(1.0, float(value)))
        self.apply_audio()
        self.save()

    def effective_music_volume(self) -> float:
        return self.get_volume("master_volume") * self.get_volume("music_volume")

    def effective_sfx_volume(self) -> float:
        return self.get_volume("master_volume") * self.get_volume("sfx_volume")

    def apply_audio(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.music.set_volume(self.effective_music_volume())
        except Exception:
            pass
