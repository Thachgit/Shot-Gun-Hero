

from __future__ import annotations

import pygame
from constants import BULLET_SPEED, BULLET_DAMAGE, SCREEN_WIDTH, YELLOW


class BulletError(Exception):
   

    def __init__(self, message: str) -> None:
        super().__init__(message)


class Bullet(pygame.sprite.Sprite):
   
    WIDTH: int = 16
    HEIGHT: int = 6

    def __init__(
        self,
        x: int,
        y: int,
        direction: int,
        damage: int = BULLET_DAMAGE,
    ) -> None:
        super().__init__()

        if direction not in (1, -1):
            raise BulletError(
                f"direction must be 1 (right) or -1 (left), got {direction!r}"
            )

        self.direction: int = direction
        self.damage: int = damage
        self.speed: int = BULLET_SPEED

        # Draw a simple yellow rectangle as the bullet sprite
        self.image = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        self.image.fill(YELLOW)

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.centery = y

    # ── Update ────────────────────────────────────────────────────────────────

    def update(self, *args: object, **kwargs: object) -> None:  # type: ignore[override]
        
        self.rect.x += self.speed * self.direction

        off_right = self.rect.left > SCREEN_WIDTH
        off_left  = self.rect.right < 0
        if off_right or off_left:
            self.kill()  # remove from all sprite groups