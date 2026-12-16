"""Scoreboard module displaying score, coins, lives, difficulty, and sprite-rendered math expressions."""

import os
from chalk_holder import ChalkHolder
import pygame
import pygame.font
from pygame.sprite import Group
from settings import BASE_DIR, DIFFICULTY_PROFILES, IMAGE_EXTENSIONS, load_clean_sprite

SYMBOL_ALIASES = {
    "0": ("0",),
    "1": ("1",),
    "2": ("2",),
    "3": ("3",),
    "4": ("4",),
    "5": ("5",),
    "6": ("6",),
    "7": ("7",),
    "8": ("8",),
    "9": ("9",),
    "+": ("plus", "add"),
    "-": ("minus", "sub"),
    "×": ("mul", "multiply", "times", "x"),
    "*": ("mul", "multiply", "times", "x"),
    "÷": ("div", "divide"),
    "/": ("div", "divide"),
    "=": ("equal", "equals", "eq"),
    "?": ("question", "qmark"),
    "(": ("lparen", "open_paren"),
    ")": ("rparen", "close_paren"),
}


class Scoreboard:
    """Render HUD indicators and the sprite-composed math expression box at the top."""

    def __init__(self, ai_settings, screen, stats, holder) -> None:
        """Initialize scoreboard attributes, fonts, and chalk glyph sprites."""
        self.screen = screen
        self.screen_rect = screen.get_rect()
        self.ai_settings = ai_settings
        self.stats = stats
        self.player_holder = holder

        self.text_color = (235, 242, 255)
        self.gold_color = (250, 204, 21)
        self.cyan_color = (0, 245, 212)
        self.font = pygame.font.SysFont(None, 30, bold=True)
        self.math_font = pygame.font.SysFont(None, 46, bold=True)
        self.small_font = pygame.font.SysFont(None, 23, bold=True)

        self.glyph_sprites: dict[str, pygame.Surface] = {}
        self._load_glyph_sprites()
        self.prep_all()

    def _load_glyph_sprites(self) -> None:
        """Load 0-9 digits and math operator sprites from assets/digits/ or assets/symbols/."""
        search_dirs = [
            os.path.join(BASE_DIR, "assets", "digits"),
            os.path.join(BASE_DIR, "assets", "symbols"),
            os.path.join(BASE_DIR, "digits"),
            os.path.join(BASE_DIR, "symbols"),
        ]
        os.makedirs(search_dirs[1], exist_ok=True)

        found_by_stem: dict[str, str] = {}
        for folder in search_dirs:
            if not os.path.isdir(folder):
                continue
            for fname in sorted(os.listdir(folder)):
                stem, ext = os.path.splitext(fname)
                if ext.lower() in IMAGE_EXTENSIONS:
                    key = stem.lower()
                    if key not in found_by_stem:
                        found_by_stem[key] = os.path.join(folder, fname)

        for char, aliases in SYMBOL_ALIASES.items():
            for alias in aliases:
                if alias in found_by_stem:
                    self.glyph_sprites[char] = load_clean_sprite(
                        found_by_stem[alias], (28, 38)
                    )
                    break

    def prep_all(self) -> None:
        """Prepare all HUD text surfaces."""
        self.prep_score()
        self.prep_high_score()
        self.prep_math_question()
        self.prep_level()
        self.prep_holders()

    def prep_score(self) -> None:
        """Render the current score."""
        score_str = f"SCORE: {self.stats.score:,}"
        self.score_image = self.font.render(score_str, True, self.text_color)
        self.score_rect = self.score_image.get_rect()
        self.score_rect.right = self.screen_rect.right - 20
        self.score_rect.top = 14

    def prep_high_score(self) -> None:
        """Render coins and max score."""
        top_str = f"COINS: {self.stats.coins} | MAX: {self.stats.max_score:,}"
        self.high_score_image = self.small_font.render(
            top_str, True, self.gold_color
        )
        self.high_score_rect = self.high_score_image.get_rect()
        self.high_score_rect.right = self.score_rect.right
        self.high_score_rect.top = self.score_rect.bottom + 6

    def _render_char_glyph(self, ch: str, glyph_h: int) -> pygame.Surface:
        """Render a single character using its chalk sprite if available, else chalk font."""
        if ch in self.glyph_sprites:
            base = self.glyph_sprites[ch]
            aspect = base.get_width() / max(1, base.get_height())
            glyph_w = max(14, int(glyph_h * aspect))
            return pygame.transform.smoothscale(base, (glyph_w, glyph_h))

        shadow = self.math_font.render(ch, True, (10, 15, 20))
        fg = self.math_font.render(ch, True, (245, 250, 245))
        surf = pygame.Surface(
            (fg.get_width() + 2, fg.get_height() + 2), pygame.SRCALPHA
        )
        surf.blit(shadow, (2, 2))
        surf.blit(fg, (0, 0))
        return surf

    def prep_math_question(self) -> None:
        """Compose the top arithmetic expression out of digit and operator sprites."""
        expr = self.stats.math_expression
        glyph_h = 36
        space_w = 10
        char_gap = 2

        pieces: list[pygame.Surface | int] = []
        total_w = 0
        max_h = glyph_h

        for ch in expr:
            if ch == " ":
                pieces.append(space_w)
                total_w += space_w
            else:
                g_surf = self._render_char_glyph(ch, glyph_h)
                pieces.append(g_surf)
                total_w += g_surf.get_width() + char_gap
                max_h = max(max_h, g_surf.get_height())

        total_w = max(1, total_w)
        composed = pygame.Surface((total_w, max_h), pygame.SRCALPHA)
        x_cursor = 0

        for item in pieces:
            if isinstance(item, int):
                x_cursor += item
            else:
                y_pos = (max_h - item.get_height()) // 2
                composed.blit(item, (x_cursor, y_pos))
                x_cursor += item.get_width() + char_gap

        self.math_image = composed
        self.math_rect = self.math_image.get_rect()
        self.math_rect.centerx = self.screen_rect.centerx
        self.math_rect.top = 18

    def prep_level(self) -> None:
        """Render the current wave level and selected difficulty mode."""
        diff_label = DIFFICULTY_PROFILES[self.stats.difficulty]["label"].upper()
        level_str = f"WAVE: {self.stats.level} | {diff_label}"
        self.level_image = self.small_font.render(
            level_str, True, self.cyan_color
        )
        self.level_rect = self.level_image.get_rect()
        self.level_rect.right = self.score_rect.right
        self.level_rect.top = self.high_score_rect.bottom + 6

    def prep_holders(self) -> None:
        """Render remaining lives as mini chalk holder icons."""
        self.holders = Group()
        max_icons = min(self.stats.holders_left, 8)
        for holder_number in range(max_icons):
            mini_holder = ChalkHolder(
                self.ai_settings, self.screen, self.player_holder.holder_index
            )
            mini_holder.image = pygame.transform.smoothscale(
                mini_holder.image, (32, 30)
            )
            mini_holder.rect = mini_holder.image.get_rect()
            mini_holder.rect.x = 15 + holder_number * (mini_holder.rect.width + 6)
            mini_holder.rect.y = 14
            self.holders.add(mini_holder)

    def show_score(self) -> None:
        """Blit all HUD elements and the top chalkboard math box onto the screen."""
        self.screen.blit(self.score_image, self.score_rect)
        self.screen.blit(self.high_score_image, self.high_score_rect)
        self.screen.blit(self.level_image, self.level_rect)
        self.holders.draw(self.screen)

        box_rect = self.math_rect.inflate(42, 18)
        pygame.draw.rect(self.screen, (18, 42, 30), box_rect, border_radius=10)
        pygame.draw.rect(
            self.screen, (220, 235, 225), box_rect, width=2, border_radius=10
        )
        self.screen.blit(self.math_image, self.math_rect)

        now = pygame.time.get_ticks()
        y_pos = 52

        if now < self.stats.protect_end_ms:
            rem = (self.stats.protect_end_ms - now) / 1000.0
            p_txt = f"[E] SHIELD ACTIVE: {rem:.1f}s"
            p_col = (74, 222, 128)
        else:
            p_txt = f"[E] Shield Charges: {self.stats.protect_count}"
            p_col = (185, 200, 230)

        p_surf = self.small_font.render(p_txt, True, p_col)
        self.screen.blit(p_surf, (16, y_pos))

        if self.stats.has_bomb:
            elapsed = now - self.stats.last_bomb_ms
            cd = self.ai_settings.bomb_cooldown_ms
            if elapsed >= cd:
                b_txt = "[F] ERASER READY!"
                b_col = (250, 204, 21)
            else:
                b_txt = f"[F] Eraser Cooldown: {(cd - elapsed) / 1000.0:.1f}s"
                b_col = (170, 180, 200)
            b_surf = self.small_font.render(b_txt, True, b_col)
            self.screen.blit(b_surf, (16, y_pos + 24))
