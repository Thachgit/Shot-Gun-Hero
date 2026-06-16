

from __future__ import annotations

import pygame
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, BLACK, RED, YELLOW, GREEN, DARK,
)


# ── Exception ─────────────────────────────────────────────────────────────────

class HUDInitError(RuntimeError):
    

    def __init__(self) -> None:
        super().__init__(
            "pygame.font is not initialised. Call pygame.init() first."
        )


# ── Utility functions ─────────────────────────────────────────────────────────

def _render_text_with_shadow(
    font: pygame.font.Font,
    text: str,
    colour: tuple[int, int, int],
    shadow_colour: tuple[int, int, int] = BLACK,
    offset: int = 2,
) -> pygame.Surface:
    
    shadow  = font.render(text, True, shadow_colour)
    fg      = font.render(text, True, colour)
    w = fg.get_width() + offset
    h = fg.get_height() + offset
    out = pygame.Surface((w, h), pygame.SRCALPHA)
    out.blit(shadow, (offset, offset))
    out.blit(fg, (0, 0))
    return out


# ── HUD class ─────────────────────────────────────────────────────────────────

class HUD:
    

    def __init__(self, screen: pygame.Surface) -> None:
        if not pygame.font.get_init():
            raise HUDInitError()

        self.screen = screen
        self.font_big   = pygame.font.SysFont("Arial", 36, bold=True)
        self.font_med   = pygame.font.SysFont("Arial", 24, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 18)

    # ── Main draw call ────────────────────────────────────────────────────────

    def draw(
        self,
        level: int,
        health: int,
        max_health: int,
        enemies_left: int,
    ) -> None:
       
        self._draw_level(level)
        self._draw_health_bar(health, max_health)
        self._draw_enemies_left(enemies_left)
        self._draw_controls_hint()

    def draw_level_complete(self, level: int) -> None:
       
        self._draw_banner(
            f"Level {level} Clear!",
            sub="Press ENTER to continue",
            colour=YELLOW,
        )

    def draw_game_over(self) -> None:
        
        self._draw_banner(
            "GAME OVER",
            sub="Press R to restart",
            colour=RED,
        )

    def draw_victory(self) -> None:
        
        self._draw_banner(
            "YOU WIN!",
            sub="All 10 levels conquered — press R to play again",
            colour=GREEN,
        )

    # ── Private helpers ───────────────────────────────────────────────────────

    def _draw_level(self, level: int) -> None:
        surf = _render_text_with_shadow(
            self.font_med, f"Level {level} / 10", WHITE
        )
        self.screen.blit(surf, (10, 10))

    def _draw_health_bar(self, health: int, max_health: int) -> None:
        bar_x, bar_y = SCREEN_WIDTH - 210, 14
        bar_w, bar_h = 190, 20

        # Background
        pygame.draw.rect(self.screen, (80, 0, 0), (bar_x, bar_y, bar_w, bar_h))
        # Fill
        fill = int(bar_w * max(0, health) / max_health)
        pygame.draw.rect(self.screen, RED, (bar_x, bar_y, fill, bar_h))
        # Border
        pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 2)
        # Label
        label = _render_text_with_shadow(self.font_small, f"HP  {health}/{max_health}", WHITE)
        self.screen.blit(label, (bar_x + 4, bar_y + 2))

    def _draw_enemies_left(self, enemies_left: int) -> None:
        surf = _render_text_with_shadow(
            self.font_small, f"Enemies: {enemies_left}", YELLOW
        )
        self.screen.blit(surf, (10, 40))

    def _draw_controls_hint(self) -> None:
        hint = "WASD/Arrows: Move   F/Click: Shoot"
        surf = _render_text_with_shadow(self.font_small, hint, (180, 180, 180))
        self.screen.blit(surf, (SCREEN_WIDTH // 2 - surf.get_width() // 2, SCREEN_HEIGHT - 26))

    def _draw_banner(
        self,
        title: str,
        sub: str,
        colour: tuple[int, int, int],
    ) -> None:
        
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        # Title
        t_surf = _render_text_with_shadow(self.font_big, title, colour)
        self.screen.blit(
            t_surf,
            (SCREEN_WIDTH // 2 - t_surf.get_width() // 2,
             SCREEN_HEIGHT // 2 - 50),
        )

        # Sub-text
        s_surf = _render_text_with_shadow(self.font_med, sub, WHITE)
        self.screen.blit(
            s_surf,
            (SCREEN_WIDTH // 2 - s_surf.get_width() // 2,
             SCREEN_HEIGHT // 2 + 10),
        )