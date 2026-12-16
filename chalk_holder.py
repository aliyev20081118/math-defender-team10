"""Player chalk holder skins and movement physics module."""

import pygame
from pygame.sprite import Sprite
from settings import get_folder_images, load_clean_sprite

HOLDER_CATALOG = [
    {
        "id": 0,
        "title": "Classic Chalk Tray",
        "subtitle": "Classic Wooden Skin",
        "price": 0,
        "bonus_lives": 0,
        "weapon": "standard",
    },
    {
        "id": 1,
        "title": "Cobalt Chalk Box",
        "subtitle": "Cobalt Blue Skin",
        "price": 150,
        "bonus_lives": 0,
        "weapon": "cobalt",
    },
    {
        "id": 2,
        "title": "Golden Chalk Set",
        "subtitle": "Golden Skin | +4 Extra Lives",
        "price": 250,
        "bonus_lives": 4,
        "weapon": "gold",
    },
]


class ChalkHolder(Sprite):
    """Player-controlled chalk holder moving along the chalkboard."""

    def __init__(self, ai_settings, screen, holder_index: int = 0) -> None:
        """Load chalk holder skin sprites and set initial screen coordinates."""
        super().__init__()
        self.screen = screen
        self.ai_settings = ai_settings
        self.screen_rect = screen.get_rect()

        self.holder_files = (
            get_folder_images("chalk_holder")
            or get_folder_images("holder")
        )
        self.previews: dict[int, pygame.Surface] = {}
        self.vertical_surfaces: dict[int, pygame.Surface] = {}
        self.sideways_surfaces: dict[int, pygame.Surface] = {}

        for idx in range(3):
            base_surf = self._create_surface(idx, (68, 64))
            self.vertical_surfaces[idx] = base_surf
            self.sideways_surfaces[idx] = pygame.transform.rotate(base_surf, -90)
            self.previews[idx] = self._create_surface(idx, (62, 62))

        self.holder_index = 0
        self.sideways_mode = False
        self.specs = HOLDER_CATALOG[0]
        self.image = self.vertical_surfaces[0]
        self.rect = self.image.get_rect()

        self.center = float(self.screen_rect.centerx)
        self.centery = float(self.screen_rect.centery)

        self.moving_right = False
        self.moving_left = False
        self.moving_up = False
        self.moving_down = False
        self.turbo = False

        self.set_holder_index(holder_index)
        self.reset_position(sideways=False)

    def set_holder_index(self, index: int) -> None:
        """Select the active chalk holder skin (0, 1, or 2)."""
        if 0 <= index < len(HOLDER_CATALOG):
            self.holder_index = index
            self.specs = HOLDER_CATALOG[index]
            self._refresh_orientation_surface()

    def _refresh_orientation_surface(self) -> None:
        """Update sprite orientation for Vertical or Sideways mode."""
        if self.sideways_mode:
            self.image = self.sideways_surfaces[self.holder_index]
        else:
            self.image = self.vertical_surfaces[self.holder_index]
        self.rect = self.image.get_rect()

    def reset_position(self, sideways: bool = False) -> None:
        """Place the chalk holder at its starting position based on the active mode."""
        self.sideways_mode = sideways
        self._refresh_orientation_surface()
        if sideways:
            self.rect.left = 18
            self.rect.centery = self.screen_rect.centery
            self.center = float(self.rect.centerx)
            self.centery = float(self.rect.centery)
        else:
            self.rect.centerx = self.screen_rect.centerx
            self.rect.bottom = self.screen_rect.bottom - 14
            self.center = float(self.rect.centerx)
            self.centery = float(self.rect.centery)

    def _create_surface(
        self, index: int, size: tuple[int, int]
    ) -> pygame.Surface:
        """Load custom skin image from assets/chalk_holder/ or draw a chalk stick & holder."""
        if index < len(self.holder_files):
            return load_clean_sprite(self.holder_files[index], size)

        w, h = size
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        palettes = [
            ((248, 250, 252), (168, 114, 68), (210, 220, 230)),
            ((135, 206, 250), (45, 105, 195), (190, 230, 255)),
            ((255, 224, 120), (140, 82, 42), (250, 204, 21)),
        ]
        chalk_col, tray_col, trim_col = palettes[index % 3]
        cx = w // 2

        chalk_rect = pygame.Rect(cx - 6, 6, 12, h - 22)
        pygame.draw.rect(surf, chalk_col, chalk_rect, border_radius=3)
        pygame.draw.rect(surf, trim_col, chalk_rect, width=1, border_radius=3)

        tray_rect = pygame.Rect(8, h - 22, w - 16, 16)
        pygame.draw.rect(surf, tray_col, tray_rect, border_radius=5)
        pygame.draw.rect(surf, trim_col, tray_rect, width=2, border_radius=5)
        return surf

    def update(self) -> None:
        """Update chalk holder position with sub-pixel precision."""
        speed = self.ai_settings.holder_speed_factor
        if self.turbo:
            speed *= self.ai_settings.turbo_multiplier

        if self.sideways_mode:
            if self.moving_up and self.rect.top > 56:
                self.centery -= speed
            if self.moving_down and self.rect.bottom < self.screen_rect.bottom - 8:
                self.centery += speed
            self.rect.centery = int(self.centery)
        else:
            if self.moving_right and self.rect.right < self.screen_rect.right:
                self.center += speed
            if self.moving_left and self.rect.left > 0:
                self.center -= speed
            self.rect.centerx = int(self.center)

    def blitme(self) -> None:
        """Draw the chalk holder on the screen."""
        self.screen.blit(self.image, self.rect)
