

from __future__ import annotations

import pygame
from constants import (
    GRAVITY, JUMP_STRENGTH, PLAYER_SPEED,
    PLAYER_MAX_HEALTH, SCREEN_WIDTH, SCREEN_HEIGHT,
    GREEN, RED,
)
from asset_loader import load_image
from bullet import Bullet


# ── Exceptions ────────────────────────────────────────────────────────────────

class PlayerDeadError(Exception):
    

    def __init__(self, player_name: str = "Hero") -> None:
        super().__init__(f"Player '{player_name}' is dead and cannot act.")


# ── Helper functions ──────────────────────────────────────────────────────────

def _clamp(value: float, lo: float, hi: float) -> float:
    
    return max(lo, min(hi, value))


# ── Player class ──────────────────────────────────────────────────────────────

class Player(pygame.sprite.Sprite):
   

    FIRE_COOLDOWN_MS: int = 300   # milliseconds between shots
    SPRITE_SIZE: tuple[int, int] = (64, 80)
    HEALTH_BAR_W: int = 60
    HEALTH_BAR_H: int = 8

    def __init__(
        self,
        x: int,
        y: int,
        shoot_group: pygame.sprite.Group,
        all_group: pygame.sprite.Group,
    ) -> None:
        super().__init__()

        # ── Sprite image ──────────────────────────────────────────────────────
        raw = load_image("characters-1.png", *self.SPRITE_SIZE)
        self.image_right: pygame.Surface = raw
        self.image_left: pygame.Surface  = pygame.transform.flip(raw, True, False)
        self.image: pygame.Surface       = self.image_right

        self.rect = self.image.get_rect(midbottom=(x, y))

        # ── Physics ───────────────────────────────────────────────────────────
        self.velocity_y: float = 0.0
        self.on_ground: bool   = False
        self.facing: int       = 1  # 1 = right, -1 = left

        # ── Stats ─────────────────────────────────────────────────────────────
        self.health: int     = PLAYER_MAX_HEALTH
        self.max_health: int = PLAYER_MAX_HEALTH
        self.alive: bool     = True

        # ── Combat ────────────────────────────────────────────────────────────
        self._shoot_group = shoot_group
        self._all_group   = all_group
        self._last_shot: int = 0  # pygame.time.get_ticks() at last shot

    # ── Properties ────────────────────────────────────────────────────────────

    @property
    def health_pct(self) -> float:
        
        return self.health / self.max_health

    # ── Public methods ────────────────────────────────────────────────────────

    def take_damage(self, amount: int) -> None:
       
        if not self.alive:
            raise PlayerDeadError()
        self.health = int(_clamp(self.health - amount, 0, self.max_health))
        if self.health == 0:
            self.alive = False

    def heal(self, amount: int) -> None:
        
        self.health = int(_clamp(self.health + amount, 0, self.max_health))

    def jump(self) -> None:
       
        if self.on_ground:
            self.velocity_y = JUMP_STRENGTH
            self.on_ground  = False

    def fire(self) -> None:
       
        now = pygame.time.get_ticks()
        if now - self._last_shot < self.FIRE_COOLDOWN_MS:
            return
        self._last_shot = now

        bx = self.rect.right if self.facing == 1 else self.rect.left
        bullet = Bullet(x=bx, y=self.rect.centery, direction=self.facing)
        self._shoot_group.add(bullet)
        self._all_group.add(bullet)

    # ── Update loop ───────────────────────────────────────────────────────────

    def update(self, *args: object, **kwargs: object) -> None:  
       
        if not self.alive:
            return

        self._handle_input()
        self._apply_gravity()
        self._clamp_to_screen()

    def draw_hud(self, surface: pygame.Surface) -> None:
        
        bar_x = self.rect.centerx - self.HEALTH_BAR_W // 2
        bar_y = self.rect.top - 14

        # Background (empty health)
        pygame.draw.rect(surface, RED,   (bar_x, bar_y, self.HEALTH_BAR_W, self.HEALTH_BAR_H))
        # Foreground (remaining health)
        fill_w = int(self.HEALTH_BAR_W * self.health_pct)
        pygame.draw.rect(surface, GREEN, (bar_x, bar_y, fill_w, self.HEALTH_BAR_H))

    # ── Private methods ───────────────────────────────────────────────────────

    def _handle_input(self) -> None:
        keys = pygame.key.get_pressed()

        # Horizontal movement
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= PLAYER_SPEED
            self.facing  = -1
            self.image   = self.image_left
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += PLAYER_SPEED
            self.facing  = 1
            self.image   = self.image_right

        # Jump
        if keys[pygame.K_UP] or keys[pygame.K_w] or keys[pygame.K_SPACE]:
            self.jump()

        # Fire
        if keys[pygame.K_f] or pygame.mouse.get_pressed()[0]:
            self.fire()

    def _apply_gravity(self) -> None:
        self.velocity_y += GRAVITY
        self.rect.y     += int(self.velocity_y)

        # Simple floor collision (stand on bottom of screen)
        floor = SCREEN_HEIGHT - 80
        if self.rect.bottom >= floor:
            self.rect.bottom = floor
            self.velocity_y  = 0
            self.on_ground   = True
        else:
            self.on_ground = False

    def _clamp_to_screen(self) -> None:
        self.rect.left  = max(0, self.rect.left)
        self.rect.right = min(SCREEN_WIDTH, self.rect.right)