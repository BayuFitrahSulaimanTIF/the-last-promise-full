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
        self.player = Player(assets, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 35))
        self.wave = 1
        self.score = 0
        self.gold = 0
        self.wood = 0
        self.enemies: list[Enemy] = []
        self.collectibles: list[Collectible] = []
        self.projectiles: list[Projectile] = []
        self.effects: list[Effect] = []
        self.floaters: list[FloatingText] = []
        self.decorations: list[Decoration] = []
        self.obstacle_rects: list[pygame.Rect] = []
        self.time = 0.0
        self.spawn_timer = 0.0
        self.game_over = False
        self.pause_button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 30, 16, 60, 42)
        self._make_tiles()
        self._make_decorations()
        self._refresh_obstacles()
        self._spawn_initial_collectibles()
        self.spawn_wave()

    def _make_tiles(self) -> None:
        self.water = self.assets.image("Terrain/Tileset/Water Background color.png")
        self.foam = self.assets.frames("Terrain/Tileset/Water Foam.png", (192, 192), scale=0.72)
        self.tiles: list[tuple[pygame.Surface, pygame.Rect]] = []
        tilemap = "Terrain/Tileset/Tilemap_color1.png"
        grass_choices = [
            (64, 64, 64, 64),
            (64, 128, 64, 64),
            (128, 64, 64, 64),
            (320, 64, 64, 64),
            (384, 128, 64, 64),
            (448, 64, 64, 64),
        ]
        edge_choices = [(0, 0, 64, 64), (128, 0, 64, 64), (320, 0, 64, 64), (512, 0, 64, 64)]
        rng = random.Random(7)
        for y in range(GROUND_TOP, SCREEN_HEIGHT, 64):
            for x in range(0, SCREEN_WIDTH, 64):
                rect = rng.choice(edge_choices if y < GROUND_TOP + 20 else grass_choices)
                img = self.assets.crop(tilemap, rect)
                self.tiles.append((img, img.get_rect(topleft=(x, y))))

    def _first_frame(self, path: str, frame_size: tuple[int, int], scale: float) -> pygame.Surface:
        # Pohon/semak dibuat static dari frame pertama agar tidak bergeser menyamping.
        return self.assets.frames(path, frame_size, scale=scale, count=1)[0]

    def _add_deco(
        self,
        image: pygame.Surface,
        foot_pos: tuple[int, int],
        *,
        collidable: bool = False,
        collision_size: tuple[int, int] | None = None,
        collision_offset: tuple[int, int] = (0, 0),
        shadow_size: tuple[int, int] | None = None,
    ) -> None:
        self.decorations.append(
            Decoration(
                image,
                foot_pos,
                shadow=True,
                collidable=collidable,
                collision_size=collision_size,
                collision_offset=collision_offset,
                shadow_size=shadow_size,
            )
        )

    def _make_decorations(self) -> None:
        A = self.assets

        # Bangunan memakai foot anchor (midbottom). Posisi sekarang menempel ke tanah/bayangan.
        building_data = [
            ("Buildings/Blue Buildings/Castle.png", (165, 288), (222, 178), (138, 56)),
            ("Buildings/Blue Buildings/Barracks.png", (336, 306), (136, 182), (104, 48)),
            ("Buildings/Blue Buildings/House1.png", (104, 505), (132, 108), (92, 42)),
            ("Buildings/Blue Buildings/House2.png", (340, 610), (118, 98), (82, 38)),
            ("Buildings/Red Buildings/Castle.png", (1115, 292), (222, 178), (138, 56)),
            ("Buildings/Red Buildings/Tower.png", (960, 300), (112, 162), (78, 48)),
            ("Buildings/Red Buildings/Barracks.png", (1165, 545), (140, 186), (108, 50)),
        ]
        for path, foot, size, collision in building_data:
            self._add_deco(A.scaled(path, size), foot, collidable=True, collision_size=collision, shadow_size=(collision[0] + 28, 20))

        # Pohon static: tidak dianimasikan lagi sehingga tidak bergeser menyamping.
        tree_data = [
            ("Terrain/Resources/Wood/Trees/Tree1.png", (132, 710), 0.58),
            ("Terrain/Resources/Wood/Trees/Tree2.png", (245, 690), 0.60),
            ("Terrain/Resources/Wood/Trees/Tree3.png", (1048, 710), 0.60),
            ("Terrain/Resources/Wood/Trees/Tree4.png", (930, 694), 0.58),
            ("Terrain/Resources/Wood/Trees/Tree1.png", (416, 295), 0.54),
            ("Terrain/Resources/Wood/Trees/Tree2.png", (780, 288), 0.54),
            ("Terrain/Resources/Wood/Trees/Tree3.png", (558, 730), 0.56),
            ("Terrain/Resources/Wood/Trees/Tree4.png", (690, 700), 0.54),
        ]
        for path, foot, scale in tree_data:
            img = self._first_frame(path, (192, 256), scale)
            self._add_deco(img, foot, collidable=True, collision_size=(50, 38), shadow_size=(72, 18))

        # Batu dan semak diperbesar serta diposisikan memakai titik kaki/bayangan.
        rock_bush_data = [
            (A.scaled("Terrain/Decorations/Rocks/Rock1.png", (78, 78)), (470, 575), (58, 34), (70, 17)),
            (A.scaled("Terrain/Decorations/Rocks/Rock2.png", (82, 82)), (590, 495), (62, 36), (74, 18)),
            (A.scaled("Terrain/Decorations/Rocks/Rock3.png", (76, 76)), (820, 450), (58, 34), (70, 17)),
            (A.scaled("Terrain/Decorations/Rocks/Rock4.png", (78, 78)), (730, 620), (58, 34), (70, 17)),
            (self._first_frame("Terrain/Decorations/Bushes/Bushe1.png", (128, 128), 0.64), (410, 470), (54, 26), (66, 14)),
            (self._first_frame("Terrain/Decorations/Bushes/Bushe2.png", (128, 128), 0.66), (650, 392), (56, 28), (68, 14)),
            (self._first_frame("Terrain/Decorations/Bushes/Bushe3.png", (128, 128), 0.64), (880, 545), (54, 26), (66, 14)),
            (self._first_frame("Terrain/Decorations/Bushes/Bushe4.png", (128, 128), 0.64), (515, 365), (54, 26), (66, 14)),
        ]
        for image, foot, collision, shadow in rock_bush_data:
            self._add_deco(image, foot, collidable=True, collision_size=collision, shadow_size=shadow)

        # Dekorasi hidup dari pack, tidak menjadi collider agar area main tetap nyaman.
        sheep_frames = A.frames("Terrain/Resources/Meat/Sheep/Sheep_Idle.png", (128, 128), scale=0.55, count=6)
        self.decorations.append(Decoration(sheep_frames, (610, 660), fps=5, shadow=True, collidable=False, shadow_size=(46, 12)))

    def _refresh_obstacles(self) -> None:
        self.obstacle_rects = [deco.collision_rect.copy() for deco in self.decorations if deco.collidable]

    def _rect_is_free(self, rect: pygame.Rect, *, keep_from_player: bool = False) -> bool:
        if rect.top < GROUND_TOP + 8 or rect.left < 8 or rect.right > SCREEN_WIDTH - 8 or rect.bottom > SCREEN_HEIGHT - 8:
            return False
        if any(rect.colliderect(obstacle.inflate(12, 12)) for obstacle in self.obstacle_rects):
            return False
        if keep_from_player and self.player.rect.inflate(240, 180).colliderect(rect):
            return False
        return True

    def _spawnable_point(self, pos: tuple[int, int], size: tuple[int, int] = (48, 48)) -> tuple[int, int]:
        rect = pygame.Rect(0, 0, *size)
        rect.center = pos
        if self._rect_is_free(rect):
            return pos
        return self.random_spawn_position(keep_from_player=False)

    def _spawn_initial_collectibles(self) -> None:
        for kind, pos in [
            ("gold", (530, 430)),
            ("wood", (455, 330)),
            ("gold", (760, 355)),
            ("wood", (300, 650)),
            ("meat", (650, 580)),
            ("gold", (910, 640)),
            ("wood", (1010, 430)),
            ("meat", (700, 500)),
        ]:
            self.collectibles.append(Collectible(self.assets, kind, self._spawnable_point(pos, (50, 50))))

    def random_spawn_position(self, *, keep_from_player: bool = True) -> tuple[int, int]:
        for _ in range(90):
            side = random.choice(["left", "right", "top", "bottom"])
            if side == "left":
                pos = (random.randint(28, 90), random.randint(GROUND_TOP + 55, SCREEN_HEIGHT - 48))
            elif side == "right":
                pos = (random.randint(SCREEN_WIDTH - 90, SCREEN_WIDTH - 28), random.randint(GROUND_TOP + 55, SCREEN_HEIGHT - 48))
            elif side == "top":
                pos = (random.randint(80, SCREEN_WIDTH - 80), random.randint(GROUND_TOP + 35, GROUND_TOP + 95))
            else:
                pos = (random.randint(80, SCREEN_WIDTH - 80), random.randint(SCREEN_HEIGHT - 88, SCREEN_HEIGHT - 28))
            rect = pygame.Rect(0, 0, 48, 48)
            rect.center = pos
            if self._rect_is_free(rect, keep_from_player=keep_from_player):
                return pos
        return random.randint(120, SCREEN_WIDTH - 120), random.randint(GROUND_TOP + 120, SCREEN_HEIGHT - 120)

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
        self.collectibles.append(Collectible(self.assets, kind, self._spawnable_point(pos, (48, 48))))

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
        was_attacking = self.player.attack_timer > 0
        self.player.update(dt, self.obstacle_rects)
        if self.player.attack_timer > 0 and not was_attacking:
            self.player_attack()

        for deco in self.decorations:
            deco.update(dt)
        self._refresh_obstacles()

        for enemy in self.enemies:
            enemy.update(dt, self.player, self.projectiles, self.obstacle_rects)
        self.enemies = [e for e in self.enemies if e.alive]

        for projectile in self.projectiles:
            projectile.update(dt)
            if any(projectile.rect.colliderect(obstacle) for obstacle in self.obstacle_rects):
                projectile.life = 0
                self.effects.append(Effect(self.assets.frames("Particle FX/Dust_02.png", (64, 64), scale=0.62), projectile.rect.center, fps=16))
            elif projectile.rect.colliderect(self.player.rect):
                self.player.damage(projectile.damage)
                projectile.life = 0
                self.effects.append(Effect(self.assets.frames("Particle FX/Dust_02.png", (64, 64), scale=0.72), projectile.rect.center, fps=16))
        self.projectiles = [p for p in self.projectiles if p.alive]

        for c in self.collectibles:
            c.update(dt)
            if c.alive and c.rect.colliderect(self.player.rect.inflate(18, 18)):
                score, heal, label, color = c.collect(self.player)
                self.score += score
                if c.kind == "gold":
                    self.gold += score
                elif c.kind == "wood":
                    self.wood += score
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
                self.collectibles.append(Collectible(self.assets, random.choice(["gold", "wood", "meat"]), self.random_spawn_position(keep_from_player=False)))
            self.spawn_wave()

        if self.player.dead:
            self.game_over = True

    def draw_background(self, surface: pygame.Surface) -> None:
        for y in range(0, GROUND_TOP, 64):
            for x in range(0, SCREEN_WIDTH, 64):
                surface.blit(self.water, (x, y))

        moon_glow = pygame.Surface((170, 170), pygame.SRCALPHA)
        pygame.draw.circle(moon_glow, (212, 226, 255, 30), (85, 85), 56)
        pygame.draw.circle(moon_glow, (244, 248, 255, 238), (85, 85), 22)
        surface.blit(moon_glow, moon_glow.get_rect(center=(SCREEN_WIDTH - 122, 68)))
        for idx, (sx, sy) in enumerate([(88, 36), (156, 58), (258, 42), (402, 72), (578, 38), (740, 65), (928, 48), (1092, 82)]):
            alpha = 150 + int(60 * ((self.time * 2 + idx * 0.3) % 1.0))
            star = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(star, (225, 232, 255, alpha), (4, 4), 2)
            surface.blit(star, (sx, sy))

        foam_frame = self.foam[int(self.time * 8) % len(self.foam)]
        for x in range(-40, SCREEN_WIDTH + 80, 128):
            surface.blit(foam_frame, (x, GROUND_TOP - 72))

        for tile, rect in self.tiles:
            surface.blit(tile, rect)

        arena_glow = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.circle(arena_glow, (255, 214, 130, 22), (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80), 220)
        surface.blit(arena_glow, (0, 0))

        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((26, 44, 86, 120))
        surface.blit(shade, (0, 0))

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        self.draw_background(surface)
        drawables: list = []
        drawables.extend(self.decorations)
        drawables.extend(self.collectibles)
        drawables.extend(self.enemies)
        drawables.extend(self.projectiles)
        drawables.extend(self.effects)
        drawables.append(self.player)
        for obj in sorted(drawables, key=lambda o: getattr(o, "rect", pygame.Rect(0, 0, 0, 0)).bottom):
            obj.draw(surface)
        for f in self.floaters:
            f.draw(surface, font)

    def draw_hud(self, surface: pygame.Surface, font: pygame.font.Font, small: pygame.font.Font) -> None:
        def outlined(text: str, fnt: pygame.font.Font, color: tuple[int, int, int], outline: tuple[int, int, int], thickness: int = 2) -> pygame.Surface:
            base = fnt.render(text, True, color)
            surf = pygame.Surface((base.get_width() + thickness * 2, base.get_height() + thickness * 2), pygame.SRCALPHA)
            for dx in range(-thickness, thickness + 1):
                for dy in range(-thickness, thickness + 1):
                    if dx == 0 and dy == 0:
                        continue
                    surf.blit(fnt.render(text, True, outline), (dx + thickness, dy + thickness))
            surf.blit(base, (thickness, thickness))
            return surf

        left_panel = pygame.Rect(18, 10, 600, 74)
        pygame.draw.rect(surface, (68, 44, 31), left_panel, border_radius=22)
        pygame.draw.rect(surface, (205, 175, 128), left_panel, 4, border_radius=22)
        inner = left_panel.inflate(-10, -10)
        pygame.draw.rect(surface, (38, 31, 33), inner, border_radius=18)

        avatar_bg = pygame.Rect(left_panel.left + 8, left_panel.top + 9, 62, 56)
        pygame.draw.rect(surface, (232, 218, 180), avatar_bg, border_radius=16)
        pygame.draw.rect(surface, (104, 80, 52), avatar_bg, 3, border_radius=16)
        avatar = pygame.transform.smoothscale(self.assets.image("UI Elements/UI Elements/Human Avatars/Avatars_01.png"), (52, 52))
        surface.blit(avatar, avatar.get_rect(center=avatar_bg.center))

        hp_box = pygame.Rect(left_panel.left + 78, left_panel.top + 13, 305, 46)
        pygame.draw.rect(surface, (110, 61, 41), hp_box, border_radius=14)
        pygame.draw.rect(surface, (207, 182, 146), hp_box, 3, border_radius=14)
        hp_bar_bg = pygame.Rect(hp_box.left + 38, hp_box.top + 9, hp_box.width - 52, 24)
        pygame.draw.rect(surface, (88, 48, 54), hp_bar_bg, border_radius=11)
        hp_fill = hp_bar_bg.copy()
        hp_fill.width = int(hp_bar_bg.width * self.player.hp / PLAYER_MAX_HP)
        pygame.draw.rect(surface, (226, 78, 70), hp_fill, border_radius=11)
        pygame.draw.rect(surface, (252, 241, 219), hp_bar_bg, 2, border_radius=11)
        pygame.draw.circle(surface, (230, 83, 74), (hp_box.left + 18, hp_box.centery), 7)
        pygame.draw.circle(surface, (255, 208, 200), (hp_box.left + 15, hp_box.centery - 2), 2)
        hp_text = outlined(f"HP {self.player.hp} / {PLAYER_MAX_HP}", pygame.font.SysFont("georgia", 19, bold=True), (246, 244, 232), (79, 40, 28), 2)
        surface.blit(hp_text, hp_text.get_rect(center=hp_bar_bg.center))

        score = outlined(f"Score {self.score:,}", pygame.font.SysFont("georgia", 18, bold=True), (246, 236, 208), (64, 40, 26), 2)
        wave = outlined(f"Wave {self.wave}", pygame.font.SysFont("georgia", 18, bold=True), (246, 236, 208), (64, 40, 26), 2)
        score_rect = score.get_rect(midleft=(hp_box.right + 12, left_panel.centery - 1))
        wave_rect = wave.get_rect(midright=(left_panel.right - 22, left_panel.centery - 1))
        surface.blit(score, score_rect)
        surface.blit(wave, wave_rect)

        self.pause_button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 30, 16, 60, 42)
        pygame.draw.rect(surface, (69, 103, 148), self.pause_button_rect, border_radius=12)
        pygame.draw.rect(surface, (205, 175, 128), self.pause_button_rect, 3, border_radius=12)
        pygame.draw.rect(surface, (35, 59, 90), self.pause_button_rect.inflate(-10, -10), border_radius=10)
        bar1 = pygame.Rect(0, 0, 8, 18)
        bar2 = pygame.Rect(0, 0, 8, 18)
        bar1.center = (self.pause_button_rect.centerx - 8, self.pause_button_rect.centery)
        bar2.center = (self.pause_button_rect.centerx + 8, self.pause_button_rect.centery)
        pygame.draw.rect(surface, (243, 233, 211), bar1, border_radius=3)
        pygame.draw.rect(surface, (243, 233, 211), bar2, border_radius=3)

        paper_color = (233, 215, 178)
        gold_panel = pygame.Rect(SCREEN_WIDTH - 336, 12, 150, 62)
        wood_panel = pygame.Rect(SCREEN_WIDTH - 180, 12, 150, 62)
        plus_panel = pygame.Rect(SCREEN_WIDTH - 50, 10, 36, 36)
        for panel in (gold_panel, wood_panel):
            pygame.draw.rect(surface, paper_color, panel, border_radius=14)
            pygame.draw.rect(surface, (120, 93, 64), panel, 3, border_radius=14)
        pygame.draw.rect(surface, (109, 76, 54), plus_panel, border_radius=10)
        pygame.draw.rect(surface, (207, 182, 146), plus_panel, 3, border_radius=10)

        coin_icon = pygame.transform.smoothscale(self.assets.image("UI Elements/UI Elements/Icons/Icon_03.png"), (30, 30))
        wood_icon = pygame.transform.smoothscale(self.assets.image("UI Elements/UI Elements/Icons/Icon_02.png"), (30, 30))
        surface.blit(coin_icon, coin_icon.get_rect(center=(gold_panel.left + 24, gold_panel.centery)))
        surface.blit(wood_icon, wood_icon.get_rect(center=(wood_panel.left + 24, wood_panel.centery)))
        gold_text = outlined(f"{self.gold}", pygame.font.SysFont("georgia", 19, bold=True), (46, 33, 24), (243, 233, 211), 1)
        wood_text = outlined(f"{self.wood}", pygame.font.SysFont("georgia", 19, bold=True), (46, 33, 24), (243, 233, 211), 1)
        surface.blit(gold_text, gold_text.get_rect(center=(gold_panel.centerx + 10, gold_panel.centery)))
        surface.blit(wood_text, wood_text.get_rect(center=(wood_panel.centerx + 10, wood_panel.centery)))
        plus = outlined("+", pygame.font.SysFont("georgia", 20, bold=True), (241, 235, 220), (58, 39, 26), 1)
        surface.blit(plus, plus.get_rect(center=plus_panel.center))

        hint = small.render("WASD / Arrow bergerak • SPACE serang • Shift sprint • P / tombol atas = pause", True, WHITE)
        hint_bg = hint.get_rect(midtop=(SCREEN_WIDTH // 2, 88)).inflate(22, 10)
        hint_surface = pygame.Surface(hint_bg.size, pygame.SRCALPHA)
        pygame.draw.rect(hint_surface, (13, 18, 28, 110), hint_surface.get_rect(), border_radius=10)
        surface.blit(hint_surface, hint_bg)
        surface.blit(hint, hint.get_rect(center=hint_bg.center))
