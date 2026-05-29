from __future__ import annotations

import random

import pygame

from src.config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    GROUND_TOP,
    PLAYER_ATTACK_DAMAGE,
    PLAYER_MAX_HP,
    PANEL,
    WHITE,
    GOLD,
    RED,
    GREEN,
)
from src.core.assets import Assets
from src.entities import (
    Player,
    Enemy,
    Collectible,
    Projectile,
    Decoration,
    Effect,
    FloatingText,
)


class World:
    def __init__(self, assets: Assets) -> None:
        self.assets = assets
        self.player = Player(assets, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
        self.wave = 1
        self.score = 0
        self.enemies: list[Enemy] = []
        self.collectibles: list[Collectible] = []
        self.projectiles: list[Projectile] = []
        self.effects: list[Effect] = []
        self.floaters: list[FloatingText] = []
        self.decorations: list[Decoration] = []
        self.time = 0.0
        self.spawn_timer = 0.0
        self.game_over = False
        self._make_tiles()
        self._make_decorations()
        self._spawn_initial_collectibles()
        self.spawn_wave()

    def _make_tiles(self) -> None:
        self.tiles: list[tuple[pygame.Surface, pygame.Rect]] = []
        self.path_tiles: list[tuple[pygame.Surface, pygame.Rect]] = []
        tilemap = "Terrain/Tileset/Tilemap_color1.png"
        grass_choices = [
            (64, 64, 64, 64),
            (64, 128, 64, 64),
            (128, 64, 64, 64),
            (320, 64, 64, 64),
            (384, 128, 64, 64),
            (448, 64, 64, 64),
        ]
        edge_choices = [(0, 64, 64, 64), (512, 64, 64, 64), (0, 128, 64, 64), (512, 128, 64, 64)]
        rng = random.Random(21)
        for y in range(0, SCREEN_HEIGHT, 64):
            for x in range(0, SCREEN_WIDTH, 64):
                # Sudut/pinggir dibuat lebih gelap/bertekstur seperti arena hutan.
                at_edge = x < 64 or x > SCREEN_WIDTH - 128 or y < 64 or y > SCREEN_HEIGHT - 128
                rect = rng.choice(edge_choices if at_edge and rng.random() < 0.35 else grass_choices)
                img = self.assets.crop(tilemap, rect)
                self.tiles.append((img, img.get_rect(topleft=(x, y))))

        # Jalur batu kecil di tengah agar map tidak polos.
        stone_rects = [(256, 192, 64, 64), (320, 192, 64, 64), (384, 192, 64, 64), (448, 192, 64, 64)]
        for i, (x, y) in enumerate([
            (455, 210), (505, 244), (560, 278), (490, 330), (545, 365), (600, 398),
            (420, 360), (380, 410), (660, 448), (715, 485),
        ]):
            img = self.assets.crop(tilemap, stone_rects[i % len(stone_rects)], scale=0.72)
            self.path_tiles.append((img, img.get_rect(center=(x, y))))

    def _add_deco(self, deco: Decoration) -> None:
        self.decorations.append(deco)

    def _make_decorations(self) -> None:
        A = self.assets

        # Semua posisi dekorasi sekarang memakai titik tanah/bayangan (midbottom), bukan center.
        # Hasilnya rumah, pohon, batu, semak, dan item tidak lagi terlihat melayang.
        buildings = [
            ("Buildings/Blue Buildings/Castle.png", (128, 303), (220, 176), (146, 48)),
            ("Buildings/Blue Buildings/Barracks.png", (270, 322), (134, 178), (88, 42)),
            ("Buildings/Blue Buildings/House1.png", (79, 430), (118, 98), (82, 32)),
            ("Buildings/Red Buildings/Castle.png", (890, 300), (220, 176), (146, 48)),
            ("Buildings/Red Buildings/Tower.png", (768, 292), (112, 154), (76, 40)),
            ("Buildings/Red Buildings/Barracks.png", (920, 430), (134, 178), (88, 42)),
        ]
        for path, feet, size, solid_size in buildings:
            self._add_deco(
                Decoration(
                    A.scaled(path, size),
                    feet,
                    shadow=True,
                    solid=True,
                    solid_size=solid_size,
                    solid_offset=(0, -4),
                )
            )

        # Pohon statis. Bug pohon bergerak kanan-kiri dihapus; yang tersisa hanya animasi frame kecil dari asset.
        tree_paths = [
            "Terrain/Resources/Wood/Trees/Tree1.png",
            "Terrain/Resources/Wood/Trees/Tree2.png",
            "Terrain/Resources/Wood/Trees/Tree3.png",
            "Terrain/Resources/Wood/Trees/Tree4.png",
        ]
        tree_positions = [
            (92, 214), (205, 238), (365, 246), (600, 232), (720, 250), (827, 535), (952, 210),
            (85, 592), (155, 592), (286, 575), (430, 585), (690, 586), (770, 588), (938, 585),
            (45, 350), (995, 352), (335, 172), (870, 178),
        ]
        for i, feet in enumerate(tree_positions):
            scale = 0.54 if feet[1] < 300 else 0.62
            frames = A.frames(tree_paths[i % len(tree_paths)], (256, 256), scale=scale, count=6)
            deco = Decoration(
                frames,
                feet,
                fps=2.0 + (i % 3) * 0.3,
                shadow=True,
                solid=True,
                solid_size=(30 if scale < 0.58 else 36, 28 if scale < 0.58 else 32),
                solid_offset=(0, -3),
            )
            if deco.anim:
                deco.anim.time = i * 0.15
            self._add_deco(deco)

        # Batu solid diperbesar dan ditempatkan di tanah sesuai bayangannya.
        for path, feet, size, solid_size in [
            ("Terrain/Decorations/Rocks/Rock1.png", (360, 382), (74, 74), (42, 23)),
            ("Terrain/Decorations/Rocks/Rock2.png", (555, 454), (86, 86), (52, 28)),
            ("Terrain/Decorations/Rocks/Rock3.png", (730, 397), (80, 80), (48, 25)),
            ("Terrain/Decorations/Rocks/Rock4.png", (420, 528), (82, 82), (50, 26)),
            ("Terrain/Decorations/Rocks/Rock1.png", (830, 505), (74, 74), (42, 23)),
            ("Terrain/Decorations/Rocks/Rock2.png", (620, 560), (68, 68), (42, 22)),
        ]:
            self._add_deco(
                Decoration(
                    A.scaled(path, size),
                    feet,
                    shadow=True,
                    solid=True,
                    solid_size=solid_size,
                    solid_offset=(0, -2),
                )
            )

        # Semak besar sebagai cover. Jika player/musuh masuk ke cover_rect, mereka disembunyikan.
        bush_data = [
            ("Terrain/Decorations/Bushes/Bushe1.png", (300, 430), 1.35, (136, 66)),
            ("Terrain/Decorations/Bushes/Bushe2.png", (493, 260), 1.28, (126, 62)),
            ("Terrain/Decorations/Bushes/Bushe3.png", (654, 350), 1.36, (136, 66)),
            ("Terrain/Decorations/Bushes/Bushe4.png", (838, 463), 1.42, (142, 70)),
            ("Terrain/Decorations/Bushes/Bushe1.png", (226, 526), 1.24, (126, 62)),
            ("Terrain/Decorations/Bushes/Bushe3.png", (590, 548), 1.38, (140, 70)),
        ]
        for i, (path, feet, scale, cover_size) in enumerate(bush_data):
            frames = A.frames(path, (128, 128), scale=scale, count=8)
            deco = Decoration(
                frames,
                feet,
                fps=2.8,
                shadow=True,
                cover=True,
                cover_size=cover_size,
                cover_offset=(0, -3),
            )
            if deco.anim:
                deco.anim.time = i * 0.13
            self._add_deco(deco)

        # Dekorasi kecil non-solid untuk memperkaya arena seperti contoh visual.
        small_decos = [
            (A.scaled("Terrain/Resources/Wood/Wood Resource/Wood Resource.png", (58, 58)), (430, 252)),
            (A.scaled("Terrain/Resources/Wood/Wood Resource/Wood Resource.png", (62, 62)), (690, 515)),
            (A.scaled("Terrain/Resources/Gold/Gold Stones/Gold Stone 3.png", (54, 54)), (350, 255)),
            (A.scaled("Terrain/Resources/Gold/Gold Stones/Gold Stone 5.png", (50, 50)), (770, 255)),
            (A.scaled("Terrain/Resources/Tools/Tool_01.png", (42, 42)), (525, 585)),
        ]
        for image, feet in small_decos:
            self._add_deco(Decoration(image, feet, shadow=True))

        # Domba kecil sebagai dekorasi hidup dari pack.
        sheep_frames = A.frames("Terrain/Resources/Meat/Sheep/Sheep_Idle.png", (128, 128), scale=0.56, count=6)
        self._add_deco(Decoration(sheep_frames, (610, 500), fps=5, shadow=True))

    def solid_rects(self) -> list[pygame.Rect]:
        return [d.solid_rect for d in self.decorations if d.solid_rect is not None]

    def cover_decorations(self) -> list[Decoration]:
        return [d for d in self.decorations if d.cover]

    def hidden_by_cover(self, rect: pygame.Rect) -> bool:
        return any(d.covers(rect) for d in self.cover_decorations())

    def _spawn_initial_collectibles(self) -> None:
        for kind, feet in [
            ("gold", (505, 395)), ("wood", (410, 328)), ("gold", (735, 285)),
            ("wood", (285, 540)), ("meat", (604, 455)), ("gold", (805, 490)),
        ]:
            self.collectibles.append(Collectible(self.assets, kind, feet))

    def random_spawn_position(self) -> tuple[int, int]:
        solids = self.solid_rects()
        for _ in range(100):
            side = random.choice(["left", "right", "top", "bottom"])
            if side == "left":
                pos = random.randint(35, 105), random.randint(GROUND_TOP + 70, SCREEN_HEIGHT - 55)
            elif side == "right":
                pos = random.randint(SCREEN_WIDTH - 105, SCREEN_WIDTH - 35), random.randint(GROUND_TOP + 70, SCREEN_HEIGHT - 55)
            elif side == "top":
                pos = random.randint(110, SCREEN_WIDTH - 110), random.randint(GROUND_TOP + 45, GROUND_TOP + 115)
            else:
                pos = random.randint(110, SCREEN_WIDTH - 110), random.randint(SCREEN_HEIGHT - 95, SCREEN_HEIGHT - 38)
            test = pygame.Rect(0, 0, 42, 42)
            test.center = pos
            if not any(test.colliderect(s) for s in solids):
                return pos
        return random.randint(120, SCREEN_WIDTH - 120), random.randint(GROUND_TOP + 100, SCREEN_HEIGHT - 100)

    def spawn_wave(self) -> None:
        count = 3 + self.wave * 2
        kinds = ["warrior", "warrior", "warrior"]
        if self.wave >= 2:
            kinds += ["lancer"]
        if self.wave >= 3:
            kinds += ["archer"]
        for _ in range(count):
            self.enemies.append(Enemy(self.assets, random.choice(kinds), self.random_spawn_position(), self.wave))
        self.floaters.append(FloatingText(f"Wave {self.wave}!", (SCREEN_WIDTH / 2, 132), GOLD))

    def spawn_collectible_drop(self, pos: tuple[int, int]) -> None:
        kind = random.choices(["gold", "wood", "meat"], weights=[5, 4, 2])[0]
        self.collectibles.append(Collectible(self.assets, kind, pos))

    def player_attack(self) -> None:
        attack_rect = self.player.attack_rect
        hit_any = False
        for enemy in list(self.enemies):
            if enemy.alive and attack_rect.colliderect(enemy.rect):
                hit_any = True
                killed = enemy.take_damage(PLAYER_ATTACK_DAMAGE)
                self.effects.append(Effect(self.assets.frames("Particle FX/Explosion_01.png", (192, 192), scale=0.34), enemy.rect.center, fps=22))
                self.floaters.append(FloatingText(f"-{PLAYER_ATTACK_DAMAGE}", (enemy.rect.centerx, enemy.rect.top), RED))
                if killed:
                    self.player.kills += 1
                    self.score += 60
                    self.floaters.append(FloatingText("+60", enemy.rect.center, GOLD))
                    if random.random() < 0.7:
                        self.spawn_collectible_drop(enemy.rect.midbottom)
        if hit_any:
            self.effects.append(Effect(self.assets.frames("Particle FX/Dust_01.png", (64, 64), scale=0.8), self.player.attack_rect.center, fps=18))

    def update(self, dt: float) -> None:
        if self.game_over:
            return
        self.time += dt

        # Dekorasi di-update lebih dulu agar collision rect selalu sinkron dengan frame terbaru.
        for deco in self.decorations:
            deco.update(dt)
        solids = self.solid_rects()

        was_attacking = self.player.attack_timer > 0
        self.player.update(dt, solids)
        if self.player.attack_timer > 0 and not was_attacking:
            self.player_attack()

        for enemy in self.enemies:
            enemy.update(dt, self.player, self.projectiles, solids)
        self.enemies = [e for e in self.enemies if e.alive]

        for projectile in self.projectiles:
            projectile.update(dt)
            if any(projectile.rect.colliderect(s) for s in solids):
                projectile.life = 0
                self.effects.append(Effect(self.assets.frames("Particle FX/Dust_02.png", (64, 64), scale=0.65), projectile.rect.center, fps=16))
                continue
            if projectile.rect.colliderect(self.player.rect):
                self.player.damage(projectile.damage)
                projectile.life = 0
                self.effects.append(Effect(self.assets.frames("Particle FX/Dust_02.png", (64, 64), scale=0.72), projectile.rect.center, fps=16))
        self.projectiles = [p for p in self.projectiles if p.alive]

        for c in self.collectibles:
            c.update(dt)
            if c.alive and c.rect.colliderect(self.player.rect.inflate(18, 18)):
                score, heal, label, color = c.collect(self.player)
                self.score += score
                self.floaters.append(FloatingText(label, c.rect.center, color))
        self.collectibles = [c for c in self.collectibles if c.alive]

        for effect in self.effects:
            effect.update(dt)
        self.effects = [e for e in self.effects if e.alive]

        for f in self.floaters:
            f.update(dt)
        self.floaters = [f for f in self.floaters if f.alive]

        if not self.enemies:
            self.wave += 1
            for _ in range(2 + self.wave // 2):
                self.collectibles.append(Collectible(self.assets, random.choice(["gold", "wood", "meat"]), self.random_spawn_position()))
            self.spawn_wave()

        if self.player.dead:
            self.game_over = True

    def draw_background(self, surface: pygame.Surface) -> None:
        for tile, rect in self.tiles:
            surface.blit(tile, rect)
        for tile, rect in self.path_tiles:
            surface.blit(tile, rect)

        # Border gelap memberi nuansa arena hutan seperti contoh visual.
        vignette = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(vignette, (0, 0, 0, 34), vignette.get_rect(), 16)
        pygame.draw.rect(vignette, (0, 0, 0, 42), (0, 0, SCREEN_WIDTH, 78))
        surface.blit(vignette, (0, 0))

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        self.draw_background(surface)
        covers = self.cover_decorations()
        cover_set = set(covers)

        drawables: list = []
        drawables.extend([d for d in self.decorations if d not in cover_set])
        drawables.extend(self.collectibles)
        drawables.extend(self.enemies)
        drawables.extend(self.projectiles)
        drawables.extend(self.effects)
        drawables.append(self.player)

        # Polymorphism: Decoration, Collectible, Enemy, Projectile, Effect, Player sama-sama punya draw().
        for obj in sorted(drawables, key=lambda o: getattr(o, "sort_y", getattr(o, "rect", pygame.Rect(0, 0, 0, 0)).bottom)):
            if isinstance(obj, (Player, Enemy)) and self.hidden_by_cover(obj.rect):
                continue
            obj.draw(surface)

        # Semak cover digambar paling depan agar benar-benar menutupi karakter di dalamnya.
        for bush in sorted(covers, key=lambda d: d.sort_y):
            bush.draw(surface)

        for f in self.floaters:
            f.draw(surface, font)

    def draw_hud(self, surface: pygame.Surface, font: pygame.font.Font, small: pygame.font.Font) -> None:
        panel = pygame.Rect(16, 14, 468, 72)
        pygame.draw.rect(surface, PANEL, panel, border_radius=18)
        pygame.draw.rect(surface, (255, 255, 255), panel, 2, border_radius=18)

        hp_bg = pygame.Rect(38, 32, 160, 18)
        hp_fg = hp_bg.copy()
        hp_fg.width = int(hp_bg.width * self.player.hp / PLAYER_MAX_HP)
        pygame.draw.rect(surface, (80, 46, 48), hp_bg, border_radius=9)
        pygame.draw.rect(surface, RED if self.player.hp < 45 else GREEN, hp_fg, border_radius=9)
        pygame.draw.rect(surface, (255, 255, 255), hp_bg, 1, border_radius=9)
        surface.blit(font.render(f"HP {self.player.hp:03d}", True, WHITE), (212, 26))
        surface.blit(font.render(f"Score {self.score}", True, GOLD), (312, 26))
        surface.blit(small.render(f"Wave {self.wave}  |  Kills {self.player.kills}", True, WHITE), (38, 58))

        help_panel = pygame.Rect(SCREEN_WIDTH - 406, 16, 386, 48)
        pygame.draw.rect(surface, (32, 39, 46, 216), help_panel, border_radius=14)
        pygame.draw.rect(surface, (255, 255, 255, 130), help_panel, 1, border_radius=14)
        txt = small.render("WASD/Arrow jalan  •  SPACE serang  •  Shift sprint", True, WHITE)
        surface.blit(txt, txt.get_rect(center=help_panel.center))
