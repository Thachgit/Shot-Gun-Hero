

from __future__ import annotations

import random
import pygame
from constants import (
    ENEMY_BASE_HEALTH, ENEMY_SPRITES,
    SCREEN_WIDTH, SCREEN_HEIGHT,
    RED, GREEN,
)
from asset_loader import load_image


# ── Exception ─────────────────────────────────────────────────────────────────

class InvalidLevelError(ValueError):


    def __init__(self, level: int, max_level: int = 10) -> None:
        super().__init__(
            f"Enemy level must be 1–{max_level}, got {level!r}"
        )


# ── Helper function ────────────────────────────────────────────────────────────

def _choose_sprite_for_level(level: int) -> str:
    
    index = (level - 1) % len(ENEMY_SPRITES)
    return ENEMY_SPRITES[index]


# ── Enemy class ────────────────────────────────────────────────────────────────

class Enemy(pygame.sprite.Sprite):
    

    SPRITE_SIZE: tuple[int, int] = (58, 72)
    CONTACT_DPS: int             = 10  # damage per second when touching player
    HEALTH_BAR_W: int            = 50
    HEALTH_BAR_H: int            = 6
    SHOOT_INTERVAL_MS: int       = 2000  # enemy fires every 2 s
    BULLET_SPEED: int            = 6
    BULLET_DAMAGE: int           = 12

    def __init__(self, x: int, y: int, level: int) -> None:
        if not (1 <= level <= 10):
            raise InvalidLevelError(level)

        super().__init__()

        self.level: int = level

        # ── Health ────────────────────────────────────────────────────────────
        self.max_health: int = ENEMY_BASE_HEALTH + (level - 1) * 15
        self.health: int     = self.max_health
        self.alive: bool     = True

        # ── Movement ──────────────────────────────────────────────────────────
        self.speed: int    = random.randint(1, 2) + level // 3
        self.direction: int = random.choice([-1, 1])

        # ── Sprite ────────────────────────────────────────────────────────────
        sprite_file = _choose_sprite_for_level(level)
        raw = load_image(sprite_file, *self.SPRITE_SIZE)
        self.image_right: pygame.Surface = raw
        self.image_left: pygame.Surface  = pygame.transform.flip(raw, True, False)
        self.image: pygame.Surface       = self.image_right

        self.rect = self.image.get_rect(midbottom=(x, y))

        # ── Shooting ──────────────────────────────────────────────────────────
        self._last_shot: int = pygame.time.get_ticks() + random.randint(0, 1500)

    # ── Properties ────────────────────────────────────────────────────────────

    @property
    def health_pct(self) -> float:
        
        return self.health / self.max_health

    # ── Public methods ────────────────────────────────────────────────────────

    def take_damage(self, amount: int) -> None:
       
        self.health = max(0, self.health - amount)
        if self.health == 0:
            self.alive = False
            self.kill()

    def try_shoot(self, bullet_group: pygame.sprite.Group, all_group: pygame.sprite.Group) -> None:
        
        from enemy_bullet import EnemyBullet  # local import avoids circular deps

        now = pygame.time.get_ticks()
        if now - self._last_shot < self.SHOOT_INTERVAL_MS:
            return
        self._last_shot = now

        bx = self.rect.right if self.direction == 1 else self.rect.left
        b  = EnemyBullet(bx, self.rect.centery, self.direction, self.BULLET_DAMAGE)
        bullet_group.add(b)
        all_group.add(b)

    # ── Update loop ───────────────────────────────────────────────────────────

    def update(self, *args: object, **kwargs: object) -> None:  # type: ignore[override]
        
        self.rect.x += self.speed * self.direction

        # Flip image to match movement direction
        self.image = self.image_right if self.direction == 1 else self.image_left

        # Bounce off screen edges
        if self.rect.right >= SCREEN_WIDTH or self.rect.left <= 0:
            self.direction *= -1

    def draw_health_bar(self, surface: pygame.Surface) -> None:
        
        bar_x = self.rect.centerx - self.HEALTH_BAR_W // 2
        bar_y = self.rect.top - 10
        pygame.draw.rect(surface, RED,   (bar_x, bar_y, self.HEALTH_BAR_W, self.HEALTH_BAR_H))
        fill_w = int(self.HEALTH_BAR_W * self.health_pct)
        pygame.draw.rect(surface, GREEN, (bar_x, bar_y, fill_w, self.HEALTH_BAR_H))