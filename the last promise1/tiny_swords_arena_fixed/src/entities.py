from __future__ import annotations

import math
import random

import pygame

from src.config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    GROUND_TOP,
    PLAYER_MAX_HP,
    PLAYER_SPEED,
    PLAYER_SPRINT_SPEED,
    PLAYER_ATTACK_DAMAGE,
    PLAYER_ATTACK_COOLDOWN,
    RED,
    GREEN,
    GOLD,
    WHITE,
)
from src.core.animation import Animation
from src.core.assets import Assets


Vec = pygame.Vector2


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def draw_shadow(surface: pygame.Surface, center: tuple[int, int], w: int = 42, h: int = 14) -> None:
    shadow = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 55), shadow.get_rect())
    surface.blit(shadow, shadow.get_rect(center=center))


def resolve_axis_collision(
    rect: pygame.Rect,
    pos: Vec,
    movement: float,
    solid_rects: list[pygame.Rect],
    axis: str,
) -> None:
    """Dorong rect keluar dari objek solid pada satu sumbu agar tidak tembus."""
    if movement == 0:
        return
    for solid in solid_rects:
        if rect.colliderect(solid):
            if axis == "x":
                if movement > 0:
                    rect.right = solid.left
                else:
                    rect.left = solid.right
                pos.x = rect.centerx
            else:
                if movement > 0:
                    rect.bottom = solid.top
                else:
                    rect.top = solid.bottom
                pos.y = rect.centery


def move_with_solid_collision(
    pos: Vec,
    rect: pygame.Rect,
    movement: Vec,
    solid_rects: list[pygame.Rect],
    *,
    min_x: int = 18,
    max_x: int = SCREEN_WIDTH - 18,
    min_y: int = GROUND_TOP + 24,
    max_y: int = SCREEN_HEIGHT - 24,
) -> None:
    """Gerakan 2D dengan collision axis-separated supaya bisa sliding di tembok."""
    # X lebih dulu supaya saat menabrak sudut objek, karakter bisa tetap bergeser di sumbu Y.
    pos.x += movement.x
    pos.x = clamp(pos.x, min_x, max_x)
    rect.centerx = round(pos.x)
    resolve_axis_collision(rect, pos, movement.x, solid_rects, "x")

    pos.y += movement.y
    pos.y = clamp(pos.y, min_y, max_y)
    rect.centery = round(pos.y)
    resolve_axis_collision(rect, pos, movement.y, solid_rects, "y")


class FloatingText:
    def __init__(self, text: str, pos: tuple[float, float], color: tuple[int, int, int]) -> None:
        self.text = text
        self.pos = Vec(pos)
        self.color = color
        self.life = 0.8
        self.font: pygame.font.Font | None = None

    @property
    def alive(self) -> bool:
        return self.life > 0

    def update(self, dt: float) -> None:
        self.life -= dt
        self.pos.y -= 36 * dt

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        alpha = int(255 * clamp(self.life / 0.8, 0, 1))
        img = font.render(self.text, True, self.color)
        img.set_alpha(alpha)
        surface.blit(img, img.get_rect(center=(round(self.pos.x), round(self.pos.y))))


class Effect:
    def __init__(self, frames: list[pygame.Surface], pos: tuple[float, float], fps: float = 16) -> None:
        self.anim = Animation(frames, fps, loop=False)
        self.pos = Vec(pos)
        self.rect = pygame.Rect(0, 0, 1, 1)
        self.rect.center = pos

    @property
    def alive(self) -> bool:
        return not self.anim.done

    def update(self, dt: float) -> None:
        self.anim.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        img = self.anim.current
        surface.blit(img, img.get_rect(center=(round(self.pos.x), round(self.pos.y))))


class Decoration:
    def __init__(
        self,
        frames: list[pygame.Surface] | pygame.Surface,
        pos: tuple[int, int],
        *,
        fps: float = 2,
        shadow: bool = True,
        y_offset: int = 0,
        solid: bool = False,
        solid_scale: tuple[float, float] = (0.55, 0.38),
        solid_anchor_y: float = 0.72,
        cover: bool = False,
        cover_scale: tuple[float, float] = (0.86, 0.58),
        cover_anchor_y: float = 0.62,
        scroll_speed: float = 0.0,
        wrap_width: int | None = None,
    ) -> None:
        if isinstance(frames, list):
            self.anim: Animation | None = Animation(frames, fps)
            self.image = frames[0]
        else:
            self.anim = None
            self.image = frames
        self.pos = Vec(pos)
        self.shadow = shadow
        self.y_offset = y_offset
        self.solid = solid
        self.solid_scale = solid_scale
        self.solid_anchor_y = solid_anchor_y
        self.cover = cover
        self.cover_scale = cover_scale
        self.cover_anchor_y = cover_anchor_y
        self.scroll_speed = scroll_speed
        self.wrap_width = wrap_width if wrap_width is not None else SCREEN_WIDTH + 256
        self.rect = self.image.get_rect(center=pos)
        self.solid_rect: pygame.Rect | None = None
        self.cover_rect: pygame.Rect | None = None
        self._sync_rects()

    def _scaled_rect(self, scale: tuple[float, float], anchor_y: float) -> pygame.Rect:
        w = max(8, int(self.rect.width * scale[0]))
        h = max(8, int(self.rect.height * scale[1]))
        r = pygame.Rect(0, 0, w, h)
        r.centerx = self.rect.centerx
        r.centery = self.rect.top + int(self.rect.height * anchor_y)
        return r

    def _sync_rects(self) -> None:
        self.rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y + self.y_offset)))
        self.solid_rect = self._scaled_rect(self.solid_scale, self.solid_anchor_y) if self.solid else None
        self.cover_rect = self._scaled_rect(self.cover_scale, self.cover_anchor_y) if self.cover else None

    def update(self, dt: float) -> None:
        if self.scroll_speed:
            self.pos.x += self.scroll_speed * dt
            # Dekorasi bergerak dari kanan ke kiri; setelah keluar layar kiri, muncul lagi dari kanan.
            if self.pos.x < -self.image.get_width():
                self.pos.x += self.wrap_width + self.image.get_width()
            elif self.pos.x > self.wrap_width + self.image.get_width():
                self.pos.x -= self.wrap_width + self.image.get_width()
        if self.anim:
            self.image = self.anim.update(dt)
        self._sync_rects()

    def covers(self, rect: pygame.Rect) -> bool:
        return bool(self.cover_rect and self.cover_rect.collidepoint(rect.center))

    def draw(self, surface: pygame.Surface) -> None:
        if self.shadow:
            draw_shadow(surface, (self.rect.centerx, self.rect.bottom - 8), max(30, self.rect.width // 3), 12)
        surface.blit(self.image, self.rect)


class Collectible:
    DATA = {
        "gold": {
            "path": "Terrain/Resources/Gold/Gold Resource/Gold_Resource.png",
            "size": (46, 46),
            "score": 35,
            "label": "+35 gold",
            "color": GOLD,
        },
        "wood": {
            "path": "Terrain/Resources/Wood/Wood Resource/Wood Resource.png",
            "size": (42, 42),
            "score": 18,
            "label": "+18 wood",
            "color": (170, 118, 72),
        },
        "meat": {
            "path": "Terrain/Resources/Meat/Meat Resource/Meat Resource.png",
            "size": (42, 42),
            "score": 8,
            "heal": 18,
            "label": "+HP",
            "color": GREEN,
        },
    }

    def __init__(self, assets: Assets, kind: str, pos: tuple[int, int]) -> None:
        self.kind = kind
        data = self.DATA[kind]
        self.image = assets.scaled(data["path"], data["size"])
        self.pos = Vec(pos)
        self.rect = self.image.get_rect(center=pos)
        self.time = random.random() * 10
        self.alive = True

    def update(self, dt: float) -> None:
        self.time += dt
        self.rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y + math.sin(self.time * 4) * 4)))

    def collect(self, player: "Player") -> tuple[int, int, str, tuple[int, int, int]]:
        data = self.DATA[self.kind]
        score = int(data.get("score", 0))
        heal = int(data.get("heal", 0))
        if heal:
            player.hp = min(PLAYER_MAX_HP, player.hp + heal)
        self.alive = False
        return score, heal, data["label"], data["color"]

    def draw(self, surface: pygame.Surface) -> None:
        draw_shadow(surface, (self.rect.centerx, self.rect.centery + 16), 28, 9)
        surface.blit(self.image, self.rect)


class Projectile:
    def __init__(self, assets: Assets, pos: tuple[float, float], velocity: pygame.Vector2, damage: int = 12) -> None:
        self.base_image = assets.scaled("Units/Red Units/Archer/Arrow.png", (42, 42))
        self.pos = Vec(pos)
        self.velocity = Vec(velocity)
        self.damage = damage
        self.life = 3.0
        self.rect = pygame.Rect(0, 0, 18, 18)
        self.rect.center = pos
        angle = -math.degrees(math.atan2(self.velocity.y, self.velocity.x))
        self.image = pygame.transform.rotate(self.base_image, angle)

    @property
    def alive(self) -> bool:
        return self.life > 0 and -80 < self.pos.x < SCREEN_WIDTH + 80 and -80 < self.pos.y < SCREEN_HEIGHT + 80

    def update(self, dt: float) -> None:
        self.life -= dt
        self.pos += self.velocity * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.image, self.image.get_rect(center=self.rect.center))


class Player:
    def __init__(self, assets: Assets, pos: tuple[int, int]) -> None:
        self.assets = assets
        self.pos = Vec(pos)
        self.rect = pygame.Rect(0, 0, 34, 42)
        self.rect.center = pos
        scale = 0.66
        self.animations = {
            "idle": Animation(assets.frames("Units/Blue Units/Warrior/Warrior_Idle.png", (192, 192), scale=scale), 8),
            "run": Animation(assets.frames("Units/Blue Units/Warrior/Warrior_Run.png", (192, 192), scale=scale), 12),
            "attack": Animation(assets.frames("Units/Blue Units/Warrior/Warrior_Attack1.png", (192, 192), scale=scale), 18, loop=False),
            "attack2": Animation(assets.frames("Units/Blue Units/Warrior/Warrior_Attack2.png", (192, 192), scale=scale), 18, loop=False),
        }
        self.state = "idle"
        self.image = self.animations[self.state].current
        self.velocity = Vec(0, 0)
        self.facing = 1
        self.hp = PLAYER_MAX_HP
        self.score = 0
        self.kills = 0
        self.attack_cooldown = 0.0
        self.attack_timer = 0.0
        self.attack_variant = False
        self.invuln = 0.0
        self.dead = False

    @property
    def attack_rect(self) -> pygame.Rect:
        rect = pygame.Rect(0, 0, 82, 68)
        rect.center = (self.rect.centerx + self.facing * 48, self.rect.centery + 2)
        return rect

    def start_attack(self) -> bool:
        if self.attack_cooldown > 0 or self.dead:
            return False
        self.attack_cooldown = PLAYER_ATTACK_COOLDOWN
        self.attack_timer = 0.22
        self.attack_variant = not self.attack_variant
        self.state = "attack2" if self.attack_variant else "attack"
        self.animations[self.state].reset()
        return True

    def update(self, dt: float, solid_rects: list[pygame.Rect] | None = None) -> None:
        solid_rects = solid_rects or []
        keys = pygame.key.get_pressed()
        direction = Vec(0, 0)
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            direction.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            direction.x += 1
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            direction.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            direction.y += 1
        if keys[pygame.K_SPACE]:
            self.start_attack()
        if direction.length_squared() > 0:
            direction = direction.normalize()
            if abs(direction.x) > 0.15:
                self.facing = 1 if direction.x > 0 else -1
        speed = PLAYER_SPRINT_SPEED if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] else PLAYER_SPEED
        self.velocity = direction * speed
        move_with_solid_collision(
            self.pos,
            self.rect,
            self.velocity * dt,
            solid_rects,
            min_x=35,
            max_x=SCREEN_WIDTH - 35,
            min_y=GROUND_TOP + 34,
            max_y=SCREEN_HEIGHT - 32,
        )

        self.attack_cooldown = max(0.0, self.attack_cooldown - dt)
        self.attack_timer = max(0.0, self.attack_timer - dt)
        self.invuln = max(0.0, self.invuln - dt)

        if self.attack_timer > 0:
            pass
        elif self.velocity.length_squared() > 0:
            self.state = "run"
        else:
            self.state = "idle"

        self.image = self.animations[self.state].update(dt)
        if self.attack_timer <= 0 and self.state in ("attack", "attack2"):
            self.state = "idle"

    def damage(self, amount: int) -> None:
        if self.invuln > 0 or self.dead:
            return
        self.hp = max(0, self.hp - amount)
        self.invuln = 0.45
        self.dead = self.hp <= 0

    def draw(self, surface: pygame.Surface) -> None:
        draw_shadow(surface, (self.rect.centerx, self.rect.bottom - 2), 46, 14)
        img = self.image
        if self.facing < 0:
            img = pygame.transform.flip(img, True, False)
        if self.invuln > 0 and int(self.invuln * 18) % 2 == 0:
            temp = img.copy()
            temp.fill((255, 255, 255, 90), special_flags=pygame.BLEND_RGBA_ADD)
            img = temp
        surface.blit(img, img.get_rect(center=self.rect.center))
        if self.attack_timer > 0:
            slash = pygame.Surface((88, 74), pygame.SRCALPHA)
            pygame.draw.arc(slash, (255, 240, 150, 180), slash.get_rect().inflate(-8, -8), -1.1, 1.1, 5)
            x = self.rect.centerx + self.facing * 44 - slash.get_width() // 2
            y = self.rect.centery - slash.get_height() // 2
            if self.facing < 0:
                slash = pygame.transform.flip(slash, True, False)
            surface.blit(slash, (x, y))


class Enemy:
    KIND_STATS = {
        "warrior": {"hp": 56, "speed": 100, "damage": 12, "range": 44, "scale": 0.64, "team": "Red", "unit": "Warrior"},
        "lancer": {"hp": 74, "speed": 122, "damage": 15, "range": 62, "scale": 0.48, "team": "Purple", "unit": "Lancer"},
        "archer": {"hp": 40, "speed": 86, "damage": 11, "range": 285, "scale": 0.62, "team": "Red", "unit": "Archer"},
    }

    def __init__(self, assets: Assets, kind: str, pos: tuple[int, int], wave: int = 1) -> None:
        self.assets = assets
        self.kind = kind
        stats = self.KIND_STATS[kind]
        self.max_hp = int(stats["hp"] + wave * 5)
        self.hp = self.max_hp
        self.speed = float(stats["speed"] + min(35, wave * 3))
        self.damage_value = int(stats["damage"] + wave * 1.2)
        self.attack_range = float(stats["range"])
        self.pos = Vec(pos)
        self.rect = pygame.Rect(0, 0, 34 if kind != "lancer" else 42, 42)
        self.rect.center = pos
        self.facing = -1
        self.state = "idle"
        self.attack_timer = 0.0
        self.attack_cooldown = random.uniform(0.2, 1.2)
        self.flash = 0.0
        self.alive = True
        self._build_animations(stats)
        self.image = self.animations["idle"].current

    def _build_animations(self, stats: dict) -> None:
        team = stats["team"]
        unit = stats["unit"]
        scale = stats["scale"]
        if self.kind == "warrior":
            base = f"Units/{team} Units/Warrior/Warrior"
            self.animations = {
                "idle": Animation(self.assets.frames(f"{base}_Idle.png", (192, 192), scale=scale), 8),
                "run": Animation(self.assets.frames(f"{base}_Run.png", (192, 192), scale=scale), 12),
                "attack": Animation(self.assets.frames(f"{base}_Attack1.png", (192, 192), scale=scale), 16, loop=False),
            }
        elif self.kind == "lancer":
            base = f"Units/{team} Units/Lancer/Lancer"
            self.animations = {
                "idle": Animation(self.assets.frames(f"{base}_Idle.png", (320, 320), scale=scale), 8),
                "run": Animation(self.assets.frames(f"{base}_Run.png", (320, 320), scale=scale), 12),
                "attack": Animation(self.assets.frames(f"{base}_Right_Attack.png", (320, 320), scale=scale), 14, loop=False),
            }
        else:
            base = f"Units/{team} Units/Archer/Archer"
            self.animations = {
                "idle": Animation(self.assets.frames(f"{base}_Idle.png", (192, 192), scale=scale), 8),
                "run": Animation(self.assets.frames(f"{base}_Run.png", (192, 192), scale=scale), 12),
                "attack": Animation(self.assets.frames(f"{base}_Shoot.png", (192, 192), scale=scale), 12, loop=False),
            }

    def take_damage(self, amount: int) -> bool:
        self.hp -= amount
        self.flash = 0.12
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def update(self, dt: float, player: Player, projectiles: list[Projectile], solid_rects: list[pygame.Rect] | None = None) -> None:
        if not self.alive:
            return
        solid_rects = solid_rects or []
        self.attack_cooldown = max(0.0, self.attack_cooldown - dt)
        self.attack_timer = max(0.0, self.attack_timer - dt)
        self.flash = max(0.0, self.flash - dt)

        to_player = player.pos - self.pos
        distance = max(0.01, to_player.length())
        direction = to_player.normalize() if distance > 0 else Vec(0, 0)
        if abs(direction.x) > 0.1:
            self.facing = 1 if direction.x > 0 else -1

        moving = False
        movement = Vec(0, 0)
        if self.kind == "archer":
            if distance > 330:
                movement = direction * self.speed * dt
                moving = True
            elif distance < 185:
                movement = -direction * self.speed * 0.75 * dt
                moving = True
            elif self.attack_cooldown <= 0:
                self.attack_timer = 0.42
                self.attack_cooldown = random.uniform(1.25, 1.7)
                self.animations["attack"].reset()
                vel = direction * 330
                projectiles.append(Projectile(self.assets, self.rect.center, vel, self.damage_value))
        else:
            if distance > self.attack_range:
                movement = direction * self.speed * dt
                moving = True
            elif self.attack_cooldown <= 0:
                self.attack_timer = 0.30
                self.attack_cooldown = 0.85 if self.kind == "warrior" else 1.05
                self.animations["attack"].reset()
                player.damage(self.damage_value)

        if movement.length_squared() > 0:
            move_with_solid_collision(self.pos, self.rect, movement, solid_rects)
        else:
            self.pos.x = clamp(self.pos.x, 18, SCREEN_WIDTH - 18)
            self.pos.y = clamp(self.pos.y, GROUND_TOP + 24, SCREEN_HEIGHT - 24)
            self.rect.center = (round(self.pos.x), round(self.pos.y))

        if self.attack_timer > 0:
            self.state = "attack"
        elif moving:
            self.state = "run"
        else:
            self.state = "idle"
        self.image = self.animations[self.state].update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        draw_shadow(surface, (self.rect.centerx, self.rect.bottom - 2), 42 if self.kind != "lancer" else 52, 13)
        img = self.image
        if self.facing < 0:
            img = pygame.transform.flip(img, True, False)
        if self.flash > 0:
            temp = img.copy()
            temp.fill((255, 255, 255, 110), special_flags=pygame.BLEND_RGBA_ADD)
            img = temp
        surface.blit(img, img.get_rect(center=self.rect.center))

        bar_w = 38
        bg = pygame.Rect(0, 0, bar_w, 6)
        bg.midbottom = (self.rect.centerx, self.rect.top - 8)
        fg = bg.copy()
        fg.width = int(bar_w * max(0, self.hp) / self.max_hp)
        pygame.draw.rect(surface, (44, 31, 31), bg, border_radius=4)
        pygame.draw.rect(surface, RED, fg, border_radius=4)
        pygame.draw.rect(surface, (25, 25, 25), bg, 1, border_radius=4)
