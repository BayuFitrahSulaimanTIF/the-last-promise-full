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
        self.player = Player(assets, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 55))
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
        self.water = self.assets.image("Terrain/Tileset/Water Background color.png")
        self.foam = self.assets.frames("Terrain/Tileset/Water Foam.png", (192, 192), scale=0.72)
        self.tiles: list[tuple[pygame.Surface, pygame.Rect]] = []
        tilemap = "Terrain/Tileset/Tilemap_color1.png"
        grass_choices = [
            (64, 64, 64, 64), (64, 128, 64, 64), (128, 64, 64, 64),
            (320, 64, 64, 64), (384, 128, 64, 64), (448, 64, 64, 64),
        ]
        edge_choices = [(0, 0, 64, 64), (128, 0, 64, 64), (320, 0, 64, 64), (512, 0, 64, 64)]
        rng = random.Random(7)
        for y in range(GROUND_TOP, SCREEN_HEIGHT, 64):
            for x in range(0, SCREEN_WIDTH, 64):
                rect = rng.choice(edge_choices if y < GROUND_TOP + 20 else grass_choices)
                img = self.assets.crop(tilemap, rect)
                self.tiles.append((img, img.get_rect(topleft=(x, y))))

    def _make_decorations(self) -> None:
        A = self.assets

        # Lapisan pohon bergerak dari kanan ke kiri sebagai efek parallax di bagian belakang arena.
        # Objek ini hanya dekorasi, tidak solid, supaya tidak mendorong player secara aneh.
        moving_tree_paths = [
            "Terrain/Resources/Wood/Trees/Tree1.png",
            "Terrain/Resources/Wood/Trees/Tree2.png",
            "Terrain/Resources/Wood/Trees/Tree3.png",
            "Terrain/Resources/Wood/Trees/Tree4.png",
        ]
        for i in range(8):
            frames = A.frames(moving_tree_paths[i % len(moving_tree_paths)], (256, 256), scale=0.42, count=6)
            deco = Decoration(
                frames,
                (SCREEN_WIDTH + i * 175, GROUND_TOP + 62 + (i % 2) * 14),
                fps=2.2,
                shadow=True,
                scroll_speed=-(18 + (i % 3) * 5),
                wrap_width=SCREEN_WIDTH + 420,
            )
            deco.anim.time = i * 0.21
            self.decorations.append(deco)

        # Bangunan utama. Semua bangunan diberi collision di area kaki/base agar tidak bisa ditembus.
        buildings = [
            ("Buildings/Blue Buildings/Castle.png", (118, 164), (185, 148), (0.72, 0.44), 0.70),
            ("Buildings/Blue Buildings/Barracks.png", (258, 190), (120, 160), (0.70, 0.42), 0.70),
            ("Buildings/Blue Buildings/House1.png", (74, 318), (110, 90), (0.74, 0.44), 0.70),
            ("Buildings/Red Buildings/Castle.png", (895, 178), (185, 148), (0.72, 0.44), 0.70),
            ("Buildings/Red Buildings/Tower.png", (778, 178), (98, 136), (0.72, 0.45), 0.70),
            ("Buildings/Red Buildings/Barracks.png", (920, 335), (120, 160), (0.70, 0.42), 0.70),
        ]
        for path, pos, size, solid_scale, anchor_y in buildings:
            self.decorations.append(
                Decoration(
                    A.scaled(path, size),
                    pos,
                    shadow=True,
                    solid=True,
                    solid_scale=solid_scale,
                    solid_anchor_y=anchor_y,
                )
            )

        # Pohon statis dibuat lebih besar dan diberi collision di batang/bagian bawah.
        tree_positions = [(118, 535), (205, 502), (840, 528), (704, 550), (365, 175), (595, 168), (860, 425)]
        tree_paths = [
            "Terrain/Resources/Wood/Trees/Tree1.png",
            "Terrain/Resources/Wood/Trees/Tree2.png",
            "Terrain/Resources/Wood/Trees/Tree3.png",
            "Terrain/Resources/Wood/Trees/Tree4.png",
        ]
        for i, pos in enumerate(tree_positions):
            frames = A.frames(tree_paths[i % len(tree_paths)], (256, 256), scale=0.57, count=6)
            deco = Decoration(
                frames,
                pos,
                fps=2.5 + (i % 2),
                shadow=True,
                solid=True,
                solid_scale=(0.30, 0.30),
                solid_anchor_y=0.78,
            )
            deco.anim.time = i * 0.17
            self.decorations.append(deco)

        # Batu diperbesar dan sekarang solid.
        for path, pos, size in [
            ("Terrain/Decorations/Rocks/Rock1.png", (420, 520), (68, 68)),
            ("Terrain/Decorations/Rocks/Rock2.png", (548, 455), (76, 76)),
            ("Terrain/Decorations/Rocks/Rock3.png", (725, 390), (70, 70)),
            ("Terrain/Decorations/Rocks/Rock4.png", (350, 380), (72, 72)),
            ("Terrain/Decorations/Rocks/Rock1.png", (828, 510), (68, 68)),
        ]:
            self.decorations.append(
                Decoration(
                    A.scaled(path, size),
                    pos,
                    shadow=True,
                    solid=True,
                    solid_scale=(0.70, 0.55),
                    solid_anchor_y=0.66,
                )
            )

        # Semak diperbesar. Semak bukan collision, tapi cover: siapa pun yang masuk semak tidak digambar.
        bush_data = [
            ("Terrain/Decorations/Bushes/Bushe1.png", (318, 420), 1.22),
            ("Terrain/Decorations/Bushes/Bushe2.png", (650, 332), 1.24),
            ("Terrain/Decorations/Bushes/Bushe3.png", (480, 250), 1.16),
            ("Terrain/Decorations/Bushes/Bushe4.png", (822, 455), 1.25),
            ("Terrain/Decorations/Bushes/Bushe1.png", (215, 405), 1.13),
            ("Terrain/Decorations/Bushes/Bushe3.png", (590, 540), 1.18),
        ]
        for i, (path, pos, scale) in enumerate(bush_data):
            frames = A.frames(path, (128, 128), scale=scale, count=8)
            deco = Decoration(
                frames,
                pos,
                fps=3.0,
                shadow=True,
                cover=True,
                cover_scale=(0.90, 0.62),
                cover_anchor_y=0.62,
            )
            deco.anim.time = i * 0.13
            self.decorations.append(deco)

        # Domba kecil sebagai dekorasi hidup dari pack.
        sheep_frames = A.frames("Terrain/Resources/Meat/Sheep/Sheep_Idle.png", (128, 128), scale=0.60, count=6)
        self.decorations.append(Decoration(sheep_frames, (610, 530), fps=5, shadow=True))

    def solid_rects(self) -> list[pygame.Rect]:
        return [d.solid_rect for d in self.decorations if d.solid_rect is not None]

    def cover_decorations(self) -> list[Decoration]:
        return [d for d in self.decorations if d.cover]

    def hidden_by_cover(self, rect: pygame.Rect) -> bool:
        return any(d.covers(rect) for d in self.cover_decorations())

    def _spawn_initial_collectibles(self) -> None:
        for kind, pos in [
            ("gold", (510, 404)), ("wood", (430, 300)), ("gold", (735, 260)),
            ("wood", (284, 520)), ("meat", (602, 455)), ("gold", (808, 497)),
        ]:
            self.collectibles.append(Collectible(self.assets, kind, pos))

    def random_spawn_position(self) -> tuple[int, int]:
        solids = self.solid_rects()
        for _ in range(80):
            side = random.choice(["left", "right", "top", "bottom"])
            if side == "left":
                pos = random.randint(25, 85), random.randint(GROUND_TOP + 55, SCREEN_HEIGHT - 45)
            elif side == "right":
                pos = random.randint(SCREEN_WIDTH - 85, SCREEN_WIDTH - 25), random.randint(GROUND_TOP + 55, SCREEN_HEIGHT - 45)
            elif side == "top":
                pos = random.randint(70, SCREEN_WIDTH - 70), random.randint(GROUND_TOP + 40, GROUND_TOP + 95)
            else:
                pos = random.randint(70, SCREEN_WIDTH - 70), random.randint(SCREEN_HEIGHT - 90, SCREEN_HEIGHT - 32)
            test = pygame.Rect(0, 0, 42, 42)
            test.center = pos
            if not any(test.colliderect(s) for s in solids):
                return pos
        return random.randint(80, SCREEN_WIDTH - 80), random.randint(GROUND_TOP + 80, SCREEN_HEIGHT - 80)

    def spawn_wave(self) -> None:
        count = 3 + self.wave * 2
        kinds = ["warrior", "warrior", "warrior"]
        if self.wave >= 2:
            kinds += ["lancer"]
        if self.wave >= 3:
            kinds += ["archer"]
        for _ in range(count):
            self.enemies.append(Enemy(self.assets, random.choice(kinds), self.random_spawn_position(), self.wave))
        self.floaters.append(FloatingText(f"Wave {self.wave}!", (SCREEN_WIDTH / 2, 135), GOLD))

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
                        self.spawn_collectible_drop(enemy.rect.center)
        if hit_any:
            self.effects.append(Effect(self.assets.frames("Particle FX/Dust_01.png", (64, 64), scale=0.8), self.player.attack_rect.center, fps=18))

    def update(self, dt: float) -> None:
        if self.game_over:
            return
        self.time += dt
        solids = self.solid_rects()
        was_attacking = self.player.attack_timer > 0
        self.player.update(dt, solids)
        # Hanya damage ketika frame attack baru dimulai.
        if self.player.attack_timer > 0 and not was_attacking:
            self.player_attack()

        for deco in self.decorations:
            deco.update(dt)
        solids = self.solid_rects()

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
        for y in range(0, GROUND_TOP, 64):
            for x in range(0, SCREEN_WIDTH, 64):
                surface.blit(self.water, (x, y))
        foam_frame = self.foam[int(self.time * 8) % len(self.foam)]
        # Foam bergerak dari kanan ke kiri agar area atas tidak terasa statis.
        foam_offset = -int(self.time * 36) % 128
        for x in range(-168 + foam_offset, SCREEN_WIDTH + 80, 128):
            surface.blit(foam_frame, (x, GROUND_TOP - 72))

        for tile, rect in self.tiles:
            surface.blit(tile, rect)

        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(shade, (0, 0, 0, 24), shade.get_rect(), 8)
        surface.blit(shade, (0, 0))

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

        for obj in sorted(drawables, key=lambda o: getattr(o, "rect", pygame.Rect(0, 0, 0, 0)).centery):
            # Semak adalah tempat bersembunyi: player dan musuh yang berada di dalamnya tidak terlihat.
            if isinstance(obj, (Player, Enemy)) and self.hidden_by_cover(obj.rect):
                continue
            obj.draw(surface)

        # Cover semak selalu digambar paling depan agar benar-benar menutup karakter di dalamnya.
        for bush in sorted(covers, key=lambda d: d.rect.centery):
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
        pygame.draw.rect(surface, (32, 39, 46, 205), help_panel, border_radius=14)
        pygame.draw.rect(surface, (255, 255, 255, 130), help_panel, 1, border_radius=14)
        txt = small.render("WASD/Arrow jalan  •  SPACE serang  •  Shift sprint", True, WHITE)
        surface.blit(txt, txt.get_rect(center=help_panel.center))
