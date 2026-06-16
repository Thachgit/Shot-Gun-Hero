

from __future__ import annotations

import random
import pygame
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    ENEMIES_PER_LEVEL, TOTAL_LEVELS,
)
from asset_loader import load_background
from enemy import Enemy


# ── Exceptions ────────────────────────────────────────────────────────────────

class LevelOutOfRangeError(IndexError):
    

    def __init__(self, requested: int) -> None:
        super().__init__(
            f"Requested level {requested} but only levels 1–{TOTAL_LEVELS} exist."
        )


# ── Spawn helper ──────────────────────────────────────────────────────────────

def _spawn_x_positions(count: int, margin: int = 80) -> list[int]:
   
    usable_width = SCREEN_WIDTH - 2 * margin
    step = usable_width // max(count, 1)
    positions = [margin + i * step + step // 2 for i in range(count)]
    random.shuffle(positions)
    return positions


# ── Level class ───────────────────────────────────────────────────────────────

class Level:
    

    FLOOR_Y: int = SCREEN_HEIGHT - 80  # y position of the ground

    def __init__(
        self,
        number: int,
        all_group: pygame.sprite.Group,
    ) -> None:
        if not (1 <= number <= TOTAL_LEVELS):
            raise LevelOutOfRangeError(number)

        self.number: int      = number
        self.complete: bool   = False

        # ── Background ────────────────────────────────────────────────────────
        self.background: pygame.Surface = load_background(
            number, SCREEN_WIDTH, SCREEN_HEIGHT
        )

        # ── Enemies ───────────────────────────────────────────────────────────
        enemy_count = ENEMIES_PER_LEVEL[number]
        xs = _spawn_x_positions(enemy_count)

        self.enemies: pygame.sprite.Group = pygame.sprite.Group()
        self.enemy_bullets: pygame.sprite.Group = pygame.sprite.Group()

        for x in xs:
            e = Enemy(x=x, y=self.FLOOR_Y, level=number)
            self.enemies.add(e)
            all_group.add(e)

        self._all_group = all_group

    # ── Properties ────────────────────────────────────────────────────────────

    @property
    def enemies_remaining(self) -> int:
        
        return len(self.enemies)

    # ── Public methods ────────────────────────────────────────────────────────

    def update(self) -> None:
        
        self.enemies.update()

        for enemy in list(self.enemies):
            enemy.try_shoot(self.enemy_bullets, self._all_group)

        self.enemy_bullets.update()

        if self.enemies_remaining == 0 and not self.complete:
            self.complete = True

    def draw(self, surface: pygame.Surface) -> None:
        
        surface.blit(self.background, (0, 0))
        self.enemies.draw(surface)
        self.enemy_bullets.draw(surface)

        # Draw enemy health bars on top
        for enemy in self.enemies:
            enemy.draw_health_bar(surface)

    def cleanup(self) -> None:
        
        for enemy in list(self.enemies):
            enemy.kill()
        for bullet in list(self.enemy_bullets):
            bullet.kill()
        self.enemies.empty()
        self.enemy_bullets.empty()