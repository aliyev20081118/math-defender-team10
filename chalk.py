"""Chalk projectile and writing track module fired from the chalk holder."""

import random
import pygame
from pygame.sprite import Sprite
from settings import get_folder_images, load_clean_sprite

_CHALK_CACHE_LOADED = False
_CHALK_VERTICAL: pygame.Surface | None = None
_CHALK_SIDEWAYS: pygame.Surface | None = None


def _ensure_chalk_surface() -> None:
    """Load the chalk sprite from assets/chalk/ if available."""
    global _CHALK_CACHE_LOADED, _CHALK_VERTICAL, _CHALK_SIDEWAYS
    if _CHALK_CACHE_LOADED:
        return
    _CHALK_CACHE_LOADED = True

    files = get_folder_images("chalk")
    if files:
        _CHALK_VERTICAL = load_clean_sprite(files[0], (16, 36))
        _CHALK_SIDEWAYS = pygame.transform.rotate(_CHALK_VERTICAL, -90)


class Chalk(Sprite):
    """Chalk projectile with a chalk-writing track effect."""

    def __init__(
        self,
        ai_settings,
        screen,
        holder,
        offset: int = 0,
        weapon_override: str | None = None,
    ) -> None:
        """Create a chalk projectile matching the selected skin and orientation."""
        super().__init__()
        self.screen = screen
        self.sideways = holder.sideways_mode
        self.weapon = weapon_override or holder.specs["weapon"]

        _ensure_chalk_surface()

        if self.weapon == "gold":
            w, h = (32, 12) if self.sideways else (12, 32)
            self.speed_factor = ai_settings.chalk_speed_factor * 1.12
            self.color = (255, 240, 175)
            self.track_color = (255, 220, 130)
        elif self.weapon == "cobalt":
            w, h = (32, 11) if self.sideways else (11, 32)
            self.speed_factor = ai_settings.chalk_speed_factor * 1.15
            self.color = (165, 225, 255)
            self.track_color = (120, 200, 255)
        else:
            w, h = (28, 10) if self.sideways else (10, 28)
            self.speed_factor = ai_settings.chalk_speed_factor
            self.color = (248, 250, 252)
            self.track_color = (225, 235, 230)

        self.sprite_image: pygame.Surface | None = None
        if _CHALK_VERTICAL is not None and _CHALK_SIDEWAYS is not None:
            base = _CHALK_SIDEWAYS if self.sideways else _CHALK_VERTICAL
            self.sprite_image = pygame.transform.smoothscale(base, (w, h))

        self.rect = pygame.Rect(0, 0, w, h)
        if self.sideways:
            self.rect.left = holder.rect.right
            self.rect.centery = holder.rect.centery + offset
        else:
            self.rect.centerx = holder.rect.centerx + offset
            self.rect.top = holder.rect.top

        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        self.chalk_track: list[tuple[int, int]] = []
        self.glyph = random.choice(["+", "−", "×", "÷", "="])
        self.glyph_font = pygame.font.SysFont(None, 20, bold=True)

    def update(self) -> None:
        """Move the chalk and record its writing trail along the board."""
        self.chalk_track.append(self.rect.center)
        if len(self.chalk_track) > 8:
            self.chalk_track.pop(0)

        if self.sideways:
            self.x += self.speed_factor
            self.rect.x = int(self.x)
        else:
            self.y -= self.speed_factor
            self.rect.y = int(self.y)

    def draw_chalk(self) -> None:
        """Draw the chalk writing track and the chalk stick on the chalkboard."""
        for idx, pos in enumerate(self.chalk_track):
            radius = max(1, (idx + 1) // 3)
            pygame.draw.circle(self.screen, self.track_color, pos, radius)

        if len(self.chalk_track) >= 2:
            pygame.draw.line(
                self.screen,
                self.track_color,
                self.chalk_track[0],
                self.rect.center,
                width=2,
            )

        if self.sprite_image is not None:
            self.screen.blit(self.sprite_image, self.rect)
        else:
            pygame.draw.rect(self.screen, self.color, self.rect, border_radius=2)
            pygame.draw.rect(
                self.screen, (180, 190, 200), self.rect, width=1, border_radius=2
            )

        if self.chalk_track:
            glyph_surf = self.glyph_font.render(self.glyph, True, self.track_color)
            gx, gy = self.chalk_track[0]
            self.screen.blit(glyph_surf, (gx + 6, gy))
