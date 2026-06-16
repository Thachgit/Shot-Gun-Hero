

from __future__ import annotations

import pathlib
import pygame

# ── Public exception ─────────────────────────────────────────────────────────

class AssetNotFoundError(FileNotFoundError):
    

    def __init__(self, filename: str, search_dir: str | pathlib.Path) -> None:
        self.filename = filename
        self.search_dir = pathlib.Path(search_dir)
        super().__init__(
            f"Asset '{filename}' not found in '{self.search_dir}'"
        )


# ── Internal helpers ─────────────────────────────────────────────────────────

def _assets_dir() -> pathlib.Path:
   
    return pathlib.Path(__file__).resolve().parent / "images"


def get_asset_path(filename: str) -> pathlib.Path:
    
    root = _assets_dir()
    path = next(root.rglob(filename), None)
    if path is None:
        raise AssetNotFoundError(filename, root)
    return path


# ── Public API ───────────────────────────────────────────────────────────────

def load_image(
    filename: str,
    width: int | None = None,
    height: int | None = None,
    convert_alpha: bool = True,
) -> pygame.Surface:
   
    path = get_asset_path(filename)
    surface = pygame.image.load(str(path))
    surface = surface.convert_alpha() if convert_alpha else surface.convert()

    if width is not None or height is not None:
        orig_w, orig_h = surface.get_size()
        new_w = width  if width  is not None else orig_w
        new_h = height if height is not None else orig_h
        surface = pygame.transform.scale(surface, (new_w, new_h))

    return surface


def load_background(level: int, screen_w: int, screen_h: int) -> pygame.Surface:
    
    from constants import LEVEL_BACKGROUNDS, TOTAL_LEVELS  # local import avoids circular deps

    if not (1 <= level <= TOTAL_LEVELS):
        raise ValueError(f"Level must be between 1 and {TOTAL_LEVELS}, got {level!r}")

    filename = LEVEL_BACKGROUNDS[level]
    return load_image(filename, width=screen_w, height=screen_h, convert_alpha=False)