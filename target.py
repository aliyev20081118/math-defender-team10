"""Smoothly moving number targets rendering custom digit sprites from assets/digits/."""

import math
import os
import random
import pygame
from pygame.sprite import Sprite
from settings import BASE_DIR, IMAGE_EXTENSIONS, get_folder_images, load_clean_sprite

_TARGET_ASSETS_LOADED = False
_TARGET_SURFACES: list[pygame.Surface] = []
_DIGIT_IMAGES: dict[str, pygame.Surface] = {}


def _ensure_target_assets(circle_size: tuple[int, int]) -> None:
    """Load circle backgrounds (assets/target/) and digit sprites 0-9 (assets/digits/)."""
    global _TARGET_ASSETS_LOADED, _TARGET_SURFACES, _DIGIT_IMAGES
    if _TARGET_ASSETS_LOADED:
        return
    _TARGET_ASSETS_LOADED = True

    bg_files = get_folder_images("target") or get_folder_images("number_bg")
    for filepath in bg_files:
        _TARGET_SURFACES.append(load_clean_sprite(filepath, circle_size))

    digits_dirs = [
        os.path.join(BASE_DIR, "assets", "digits"),
        os.path.join(BASE_DIR, "digits"),
    ]
    os.makedirs(digits_dirs[0], exist_ok=True)

    for folder in digits_dirs:
        if not os.path.isdir(folder):
            continue
        for fname in sorted(os.listdir(folder)):
            stem, ext = os.path.splitext(fname)
            if ext.lower() in IMAGE_EXTENSIONS and stem in "0123456789" and len(stem) == 1:
                if stem not in _DIGIT_IMAGES:
                    _DIGIT_IMAGES[stem] = load_clean_sprite(
                        os.path.join(folder, fname), (26, 36)
                    )


def _render_number_visual(number: int, max_width: int) -> pygame.Surface:
    """Compose a surface from 0-9 digit images if available, or fall back to font."""
    text = str(number)

    if _DIGIT_IMAGES and all(ch in _DIGIT_IMAGES for ch in text):
        digit_w, digit_h = 24, 34
        spacing = 2
        total_w = len(text) * digit_w + (len(text) - 1) * spacing

        if total_w > max_width:
            scale = max_width / total_w
            digit_w = max(12, int(digit_w * scale))
            digit_h = max(18, int(digit_h * scale))
            spacing = 1
            total_w = len(text) * digit_w + (len(text) - 1) * spacing

        composed = pygame.Surface((total_w, digit_h), pygame.SRCALPHA)
        x_cursor = 0
        for ch in text:
            scaled_digit = pygame.transform.smoothscale(
                _DIGIT_IMAGES[ch], (digit_w, digit_h)
            )
            composed.blit(scaled_digit, (x_cursor, 0))
            x_cursor += digit_w + spacing
        return composed

    font_size = 34 if abs(number) < 1000 else 26
    font = pygame.font.SysFont(None, font_size, bold=True)
    shadow_surf = font.render(text, True, (10, 15, 20))
    num_surf = font.render(text, True, (255, 255, 255))

    surf = pygame.Surface(
        (num_surf.get_width() + 2, num_surf.get_height() + 2), pygame.SRCALPHA
    )
    surf.blit(shadow_surf, (2, 2))
    surf.blit(num_surf, (0, 0))
    return surf


class NumberTarget(Sprite):
    """Circular target displaying candidate answers with calm, predictable drift."""

    def __init__(
        self,
        ai_settings,
        screen,
        number: int = 0,
        is_correct: bool = False,
        is_coin_target: bool = False,
        sideways: bool = False,
        level: int = 1,
    ) -> None:
        """Initialize the target circle and compose its digit sprites."""
        super().__init__()
        self.screen = screen
        self.ai_settings = ai_settings
        self.screen_rect = screen.get_rect()
        self.number = number
        self.is_correct = is_correct
        self.is_coin_target = is_coin_target
        self.sideways = sideways

        self.radius = 40
        diameter = self.radius * 2
        _ensure_target_assets((diameter, diameter))

        self.image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        if _TARGET_SURFACES:
            self.image.blit(random.choice(_TARGET_SURFACES), (0, 0))
        else:
            fill_color = (20, 42, 32)
            border_color = (250, 204, 21) if self.is_coin_target else (235, 245, 240)
            pygame.draw.circle(
                self.image, fill_color, (self.radius, self.radius), self.radius - 2
            )
            pygame.draw.circle(
                self.image,
                border_color,
                (self.radius, self.radius),
                self.radius - 2,
                width=3,
            )

        number_surf = _render_number_visual(number, max_width=diameter - 16)
        self.image.blit(
            number_surf, number_surf.get_rect(center=(self.radius, self.radius))
        )

        self.rect = self.image.get_rect()

        if sideways:
            self.x = float(ai_settings.screen_width + random.randint(10, 40))
            self.y = float(
                random.randint(90, ai_settings.screen_height - self.rect.height - 25)
            )
            self.vx = -ai_settings.target_fall_speed * random.uniform(0.90, 1.15)
            self.vy = random.uniform(
                -ai_settings.target_chaos_speed * 0.5,
                ai_settings.target_chaos_speed * 0.5,
            )
        else:
            margin = max(50, self.rect.width)
            max_x = max(margin + 10, ai_settings.screen_width - margin)
            self.x = float(random.randint(50, max_x))
            self.y = float(-self.rect.height - random.randint(5, 30))
            self.vy = ai_settings.target_fall_speed * random.uniform(0.90, 1.15)
            self.vx = random.uniform(
                -ai_settings.target_chaos_speed * 0.5,
                ai_settings.target_chaos_speed * 0.5,
            )

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

        # Gentle sway parameters so targets are easy to aim at
        self.wave_amp = random.uniform(0.35, 0.85)
        self.wave_freq = random.uniform(0.015, 0.035)
        self.base_points = 15 if self.is_coin_target else 10
        self.coin_reward = 10 if self.is_coin_target else 2

        self.phase = random.uniform(0.0, 2.0 * math.pi)
        self.ticks = 0
        self.chaos_timer = random.randint(90, 160)

    def update(self) -> None:
        """Move the number target smoothly with gentle drift."""
        self.ticks += 1
        self.chaos_timer -= 1

        if self.chaos_timer <= 0:
            self.chaos_timer = random.randint(90, 160)
            limit = self.ai_settings.target_chaos_speed * 0.65
            if self.sideways:
                self.vy = random.uniform(-limit, limit)
            else:
                self.vx = random.uniform(-limit, limit)

        sway = math.sin(self.ticks * self.wave_freq + self.phase) * self.wave_amp

        if self.sideways:
            self.x += self.vx
            self.y += self.vy + sway
            if self.y <= 82:
                self.y = 82.0
                self.vy = abs(self.vy)
            elif self.y + self.rect.height >= self.screen_rect.height - 12:
                self.y = float(self.screen_rect.height - 12 - self.rect.height)
                self.vy = -abs(self.vy)
        else:
            self.x += self.vx + sway
            self.y += self.vy
            if self.x <= 12:
                self.x = 12.0
                self.vx = abs(self.vx)
            elif self.x + self.rect.width >= self.screen_rect.width - 12:
                self.x = float(self.screen_rect.width - 12 - self.rect.width)
                self.vx = -abs(self.vx)

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def draw_extras(self) -> None:
        """Draw a gold coin badge on bonus coin targets."""
        if self.is_coin_target:
            coin_pos = (self.rect.right - 8, self.rect.top + 8)
            pygame.draw.circle(self.screen, (250, 204, 21), coin_pos, 6)
