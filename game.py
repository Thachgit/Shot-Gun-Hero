

from __future__ import annotations

import sys
import pygame
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, TOTAL_LEVELS,
)
from asset_loader import load_image
from player import Player
from level import Level
from hud import HUD


# ── Exception 

class GameInitError(RuntimeError):
    

    def __init__(self, reason: str) -> None:
        super().__init__(f"Game init failed: {reason}")


# ── Main game class 

class Game:
    

    LEVEL_COMPLETE_DELAY_MS: int = 2500  # show banner before advancing
    MENU_BUTTONS: tuple[str, ...] = ("Start", "Continue", "Select Level", "Exit")
    PAUSE_BUTTONS: tuple[str, ...] = ("Resume", "Home")
    MENU_FONT_SIZE: int = 32
    MENU_BUTTON_HEIGHT: int = 52
    PAUSE_BUTTON_HEIGHT: int = 52
    MENU_BUTTON_PADDING: int = 20
    MENU_BOTTOM_MARGIN: int = 40
    LEVEL_SELECT_COLUMNS: int = 5

    def __init__(self, start_level: int = 1) -> None:
        pygame.init()

        try:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        except pygame.error as exc:
            raise GameInitError(str(exc)) from exc

        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.hud   = HUD(self.screen)

        self._font = pygame.font.SysFont("Arial", self.MENU_FONT_SIZE, bold=True)
        self._interface_bg = self._load_interface_background()
        self._menu_index = 0
        self._pause_index = 0
        self._menu_mode = "main"
        self._selected_level = start_level

        self._start_level = start_level
        self._reset()
        self._state = "menu"

    # ── Public API ────────────────────────────────────────────────────────────

    def run(self) -> None:
        
        while True:
            dt = self.clock.tick(FPS)
            self._handle_events()
            self._update(dt)
            self._draw()
            pygame.display.flip()

    # ── Private: state management ─────────────────────────────────────────────

    def _reset(self) -> None:
        
        self._current_level_num: int = self._start_level
        self._level_complete_timer: int = 0

        # Sprite groups
        self._all_sprites:    pygame.sprite.Group = pygame.sprite.Group()
        self._player_bullets: pygame.sprite.Group = pygame.sprite.Group()

        self._load_level(self._current_level_num)

    def _load_level(self, number: int) -> None:
       
        # Remove old player from sprite group if present
        if hasattr(self, "_player") and self._player.alive:
            self._player.kill()

        self._player_bullets.empty()

        self._level = Level(
            number=number,
            all_group=self._all_sprites,
        )

        self._player = Player(
            x=100,
            y=SCREEN_HEIGHT - 80,
            shoot_group=self._player_bullets,
            all_group=self._all_sprites,
        )
        self._all_sprites.add(self._player)

    def _load_interface_background(self) -> pygame.Surface:
        try:
            return load_image(
                "Interface game.png",
                width=SCREEN_WIDTH,
                height=SCREEN_HEIGHT,
                convert_alpha=False,
            )
        except Exception:
            surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            surface.fill((16, 24, 48))
            return surface

    def _begin_game(self, level: int | None = None) -> None:
        if level is not None:
            self._start_level = level
            self._selected_level = level
        self._reset()
        self._state = "playing"
        self._menu_mode = "main"
        self._menu_index = 0

    def _advance_level(self) -> None:
        
        self._level.cleanup()

        next_num = self._current_level_num + 1
        if next_num > TOTAL_LEVELS:
            self._state = "victory"
            return

        self._current_level_num = next_num
        self._load_level(next_num)
        self._state = "playing"

    # ── Private: event handling ────────────────────────────────────────────────

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if self._state in ("menu", "select_level", "paused"):
                if event.type == pygame.KEYDOWN:
                    if self._state == "menu":
                        if event.key in (pygame.K_UP, pygame.K_w):
                            self._menu_index = (self._menu_index - 1) % len(self.MENU_BUTTONS)
                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            self._menu_index = (self._menu_index + 1) % len(self.MENU_BUTTONS)
                        elif event.key == pygame.K_RETURN:
                            self._activate_menu_choice()
                        elif event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            sys.exit()
                    elif self._state == "select_level":
                        if event.key == pygame.K_RETURN:
                            self._state = "menu"
                        elif event.key == pygame.K_ESCAPE:
                            self._state = "menu"
                    elif self._state == "paused":
                        if event.key in (pygame.K_UP, pygame.K_w):
                            self._pause_index = (self._pause_index - 1) % len(self.PAUSE_BUTTONS)
                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            self._pause_index = (self._pause_index + 1) % len(self.PAUSE_BUTTONS)
                        elif event.key == pygame.K_RETURN:
                            self._activate_pause_choice()
                        elif event.key == pygame.K_ESCAPE:
                            self._state = "playing"

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self._state == "menu":
                        self._try_click_menu(event.pos)
                    elif self._state == "select_level":
                        self._try_click_level_select(event.pos)
                    else:
                        self._try_click_pause(event.pos)
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    if self._state in ("game_over", "victory"):
                        self._begin_game(1)

                if event.key == pygame.K_RETURN:
                    if self._state == "level_complete":
                        self._advance_level()

                if event.key == pygame.K_p and self._state == "playing":
                    self._state = "paused"
                    self._pause_index = 0

                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

    # ── Private: update ────────────────────────────────────────────────────────

    def _update(self, dt: int) -> None:
        
        if self._state != "playing":
            return

        self._player.update()
        self._level.update()
        self._player_bullets.update()

        self._check_collisions()
        self._check_state_transitions(dt)

    def _check_collisions(self) -> None:
        

        # Player bullets hitting enemies
        hits = pygame.sprite.groupcollide(
            self._level.enemies,
            self._player_bullets,
            dokilla=False,
            dokillb=True,   
        )
        for enemy, bullets in hits.items():
            for bullet in bullets:
                enemy.take_damage(bullet.damage)

        # Enemy bullets hitting player
        enemy_hits = pygame.sprite.spritecollide(
            self._player,
            self._level.enemy_bullets,
            dokill=True,    # destroy enemy bullet
        )
        for bullet in enemy_hits:
            self._player.take_damage(bullet.damage)  # type: ignore[attr-defined]

        # Enemy body touching player
        body_hits = pygame.sprite.spritecollide(
            self._player,
            self._level.enemies,
            dokill=False,
        )
        if body_hits:
            self._player.take_damage(1)  # 1 hp per frame ≈ 60 hp/s at 60 fps

    def _check_state_transitions(self, dt: int) -> None:
        
        if not self._player.alive:
            self._state = "game_over"
            return

        if self._level.complete:
            if self._state != "level_complete":
                self._state = "level_complete"
                self._level_complete_timer = 0
            else:
                self._level_complete_timer += dt
                if self._level_complete_timer >= self.LEVEL_COMPLETE_DELAY_MS:
                    self._advance_level()

    # ── Private: draw ─────────────────────────────────────────────────────────

    def _draw(self) -> None:
       
        if self._state == "menu":
            self._draw_menu()
            return
        if self._state == "select_level":
            self._draw_level_select()
            return
        if self._state == "paused":
            self._draw_pause()
            return

        # Background + enemies are drawn by the level
        self._level.draw(self.screen)

        # Player sprite
        self.screen.blit(self._player.image, self._player.rect)
        self._player.draw_hud(self.screen)

        # Player bullets
        self._player_bullets.draw(self.screen)

        # HUD overlay
        self.hud.draw(
            level=self._current_level_num,
            health=self._player.health,
            max_health=self._player.max_health,
            enemies_left=self._level.enemies_remaining,
        )

        # State banners
        if self._state == "level_complete":
            self.hud.draw_level_complete(self._current_level_num)
        elif self._state == "game_over":
            self.hud.draw_game_over()
        elif self._state == "victory":
            self.hud.draw_victory()

    def _menu_button_rects(self) -> list[tuple[pygame.Rect, str]]:
        button_count = len(self.MENU_BUTTONS)
        button_width = 180
        total_width = button_count * button_width + (button_count - 1) * self.MENU_BUTTON_PADDING
        x = (SCREEN_WIDTH - total_width) // 2
        y = SCREEN_HEIGHT - self.MENU_BOTTOM_MARGIN - self.MENU_BUTTON_HEIGHT

        rects = []
        for label in self.MENU_BUTTONS:
            rects.append((pygame.Rect(x, y, button_width, self.MENU_BUTTON_HEIGHT), label))
            x += button_width + self.MENU_BUTTON_PADDING
        return rects

    def _pause_button_rects(self) -> list[tuple[pygame.Rect, str]]:
        button_count = len(self.PAUSE_BUTTONS)
        button_width = 160
        total_width = button_count * button_width + (button_count - 1) * self.MENU_BUTTON_PADDING
        x = (SCREEN_WIDTH - total_width) // 2
        y = SCREEN_HEIGHT // 2 - self.PAUSE_BUTTON_HEIGHT

        rects = []
        for label in self.PAUSE_BUTTONS:
            rects.append((pygame.Rect(x, y, button_width, self.PAUSE_BUTTON_HEIGHT), label))
            x += button_width + self.MENU_BUTTON_PADDING
        return rects

    def _level_select_rects(self) -> list[tuple[pygame.Rect, int]]:
        cols = self.LEVEL_SELECT_COLUMNS
        rows = (TOTAL_LEVELS + cols - 1) // cols
        button_width = (SCREEN_WIDTH - 80 - (cols - 1) * self.MENU_BUTTON_PADDING) // cols
        button_height = 56
        x0 = 40
        y0 = 120

        rects = []
        for level in range(1, TOTAL_LEVELS + 1):
            col = (level - 1) % cols
            row = (level - 1) // cols
            rect = pygame.Rect(
                x0 + col * (button_width + self.MENU_BUTTON_PADDING),
                y0 + row * (button_height + self.MENU_BUTTON_PADDING),
                button_width,
                button_height,
            )
            rects.append((rect, level))
        return rects

    def _draw_menu(self) -> None:
        self.screen.blit(self._interface_bg, (0, 0))
        title = self._font.render(TITLE, True, (255, 255, 255))
        self.screen.blit(
            title,
            (SCREEN_WIDTH // 2 - title.get_width() // 2, 80),
        )

        for index, (rect, label) in enumerate(self._menu_button_rects()):
            selected = index == self._menu_index
            colour = (255, 220, 80) if selected else (220, 220, 220)
            pygame.draw.rect(self.screen, (40, 50, 90), rect, border_radius=10)
            pygame.draw.rect(self.screen, colour, rect, 3, border_radius=10)

            text = self._font.render(label, True, colour)
            self.screen.blit(
                text,
                (rect.centerx - text.get_width() // 2, rect.centery - text.get_height() // 2),
            )

    def _draw_level_select(self) -> None:
        self.screen.blit(self._interface_bg, (0, 0))
        header = self._font.render("Select Level", True, (255, 255, 255))
        self.screen.blit(
            header,
            (SCREEN_WIDTH // 2 - header.get_width() // 2, 40),
        )

        for rect, level in self._level_select_rects():
            pygame.draw.rect(self.screen, (40, 50, 90), rect, border_radius=10)
            pygame.draw.rect(self.screen, (180, 180, 180), rect, 2, border_radius=10)
            text = self._font.render(str(level), True, (220, 220, 220))
            self.screen.blit(
                text,
                (rect.centerx - text.get_width() // 2, rect.centery - text.get_height() // 2),
            )

        hint = pygame.font.SysFont("Arial", 20, bold=False).render(
            "Press ESC to go back", True, (200, 200, 200)
        )
        self.screen.blit(
            hint,
            (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 30),
        )

    def _draw_pause(self) -> None:
        self._level.draw(self.screen)
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        title = self._font.render("Paused", True, (255, 255, 255))
        self.screen.blit(
            title,
            (SCREEN_WIDTH // 2 - title.get_width() // 2, 80),
        )

        for index, (rect, label) in enumerate(self._pause_button_rects()):
            selected = index == self._pause_index
            colour = (255, 220, 80) if selected else (220, 220, 220)
            pygame.draw.rect(self.screen, (40, 50, 90), rect, border_radius=10)
            pygame.draw.rect(self.screen, colour, rect, 3, border_radius=10)
            text = self._font.render(label, True, colour)
            self.screen.blit(
                text,
                (rect.centerx - text.get_width() // 2, rect.centery - text.get_height() // 2),
            )

    def _activate_menu_choice(self) -> None:
        choice = self.MENU_BUTTONS[self._menu_index]
        if choice == "Start":
            self._begin_game(1)
        elif choice == "Continue":
            self._state = "playing"
        elif choice == "Select Level":
            self._state = "select_level"
        elif choice == "Exit":
            pygame.quit()
            sys.exit()

    def _activate_pause_choice(self) -> None:
        choice = self.PAUSE_BUTTONS[self._pause_index]
        if choice == "Resume":
            self._state = "playing"
        elif choice == "Home":
            self._state = "menu"
            self._menu_index = 0

    def _try_click_menu(self, pos: tuple[int, int]) -> None:
        for index, (rect, label) in enumerate(self._menu_button_rects()):
            if rect.collidepoint(pos):
                self._menu_index = index
                self._activate_menu_choice()
                return

    def _try_click_level_select(self, pos: tuple[int, int]) -> None:
        for rect, level in self._level_select_rects():
            if rect.collidepoint(pos):
                self._begin_game(level)
                return

    def _try_click_pause(self, pos: tuple[int, int]) -> None:
        for index, (rect, label) in enumerate(self._pause_button_rects()):
            if rect.collidepoint(pos):
                self._pause_index = index
                self._activate_pause_choice()
                return


if __name__ == "__main__":
    Game().run()