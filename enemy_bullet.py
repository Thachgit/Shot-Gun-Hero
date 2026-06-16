"""
enemy_bullet.py — Projectiles fired by enemy units in Shotgun Hero.

Note:
    EnemyBullet is visually distinct from the player's Bullet (orange
    instead of yellow) so the player can tell them apart at a glance.

Library used: pygame (Surface, sprite, SRCALPHA).
"""

from __future__ import annotations

import pygame
from constants import SCREEN_WIDTH, ORANGE


class EnemyBullet(pygame.sprite.Sprite):

    WIDTH:  int = 14
    HEIGHT: int = 5
    SPEED:  int = 5

    def __init__(
        self,
        x: int,
        y: int,
        direction: int,
        damage: int,
    ) -> None:
        super().__init__()

        self.direction: int = direction
        self.damage: int    = damage

        # Draw an orange rectangle to distinguish from player bullets
        self.image = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        self.image.fill(ORANGE)

        self.rect = self.image.get_rect()
        self.rect.x       = x
        self.rect.centery = y

    def update(self, *args: object, **kwargs: object) -> None:  # type: ignore[override]
       
        self.rect.x += self.SPEED * self.direction

        if self.rect.left > SCREEN_WIDTH or self.rect.right < 0:
            self.kill()