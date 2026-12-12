"""Main menu, chalk holder skin shop, difficulty selector, and power-up store module."""

from chalk_holder import HOLDER_CATALOG
import pygame
from settings import DIFFICULTY_PROFILES


class GameMenu:
    """Manage the Math Board Defender main menu interface."""

    def __init__(self, ai_settings, screen, stats, holder) -> None:
        """Initialize menu layout rectangles and fonts."""
        self.ai_settings = ai_settings
        self.screen = screen
        self.screen_rect = screen.get_rect()
        self.stats = stats
        self.holder = holder
        self.sideways_mode = False

        self.title_font = pygame.font.SysFont(None, 56, bold=True)
        self.sub_header_font = pygame.font.SysFont(None, 34, bold=True)
        self.card_title_font = pygame.font.SysFont(None, 30, bold=True)
        self.card_sub_font = pygame.font.SysFont(None, 22)
        self.card_status_font = pygame.font.SysFont(None, 23, bold=True)
        self.small_btn_font = pygame.font.SysFont(None, 22, bold=True)
        self.play_btn_font = pygame.font.SysFont(None, 36, bold=True)
        self.footer_font = pygame.font.SysFont(None, 22, bold=True)
        self.toast_font = pygame.font.SysFont(None, 25, bold=True)

        cx = self.screen_rect.centerx
        card_w, card_h = 330, 240
        gap = 36
        start_x = cx - (card_w * 3 + gap * 2) // 2
        cards_y = 165

        self.card_rects = [
            pygame.Rect(start_x + i * (card_w + gap), cards_y, card_w, card_h)
            for i in range(3)
        ]

        # Left column: Mode toggle + Difficulty toggle side by side
        c1 = self.card_rects[0]
        half_w = (c1.width - 8) // 2
        self.mode_btn_rect = pygame.Rect(c1.x, c1.bottom + 12, half_w, 42)
        self.diff_btn_rect = pygame.Rect(
            c1.x + half_w + 8, c1.bottom + 12, half_w, 42
        )

        c2 = self.card_rects[1]
        self.bomb_btn_rect = pygame.Rect(c2.x, c2.bottom + 12, c2.width, 42)

        c3 = self.card_rects[2]
        self.protect_btn_rect = pygame.Rect(c3.x, c3.bottom + 12, c3.width, 42)

        self.play_btn_rect = pygame.Rect(0, 0, 340, 56)
        self.play_btn_rect.centerx = cx
        self.play_btn_rect.top = self.bomb_btn_rect.bottom + 28

        self.status_message = ""
        self.status_color = (0, 255, 195)
        self.status_expire_ms = 0

    def set_toast(self, text: str, color: tuple[int, int, int]) -> None:
        """Display a temporary status toast message."""
        self.status_message = text
        self.status_color = color
        self.status_expire_ms = pygame.time.get_ticks() + 2400

    def toggle_mode(self) -> None:
        """Switch between Classic Vertical and Sideways modes."""
        self.sideways_mode = not self.sideways_mode
        mode_name = (
            "Sideways Mode (Horizontal)"
            if self.sideways_mode
            else "Classic Mode (Vertical)"
        )
        self.set_toast(f"Mode toggled: {mode_name}", (0, 255, 195))

    def cycle_difficulty(self) -> None:
        """Cycle between Easy, Medium, and Hard difficulty levels."""
        new_diff = self.stats.cycle_difficulty()
        label = DIFFICULTY_PROFILES[new_diff]["label"]
        self.set_toast(f"Difficulty set to: {label}", (250, 204, 21))

    def handle_click(self, pos: tuple[int, int]) -> bool:
        """Process mouse clicks on skin cards and standalone power-up buttons."""
        for idx, rect in enumerate(self.card_rects):
            if rect.collidepoint(pos):
                self._on_holder_card_click(idx)
                return False

        if self.mode_btn_rect.collidepoint(pos):
            self.toggle_mode()
            return False

        if self.diff_btn_rect.collidepoint(pos):
            self.cycle_difficulty()
            return False

        if self.bomb_btn_rect.collidepoint(pos):
            self._buy_bomb()
            return False

        if self.protect_btn_rect.collidepoint(pos):
            self._buy_protect()
            return False

        if self.play_btn_rect.collidepoint(pos):
            return True

        return False

    def _on_holder_card_click(self, idx: int) -> None:
        """Select an unlocked skin or purchase a new one with coins."""
        spec = HOLDER_CATALOG[idx]
        if idx in self.stats.unlocked_holders:
            self.stats.selected_holder = idx
            self.holder.set_holder_index(idx)
            self.stats.save_progress()
            self.set_toast(f"{spec['title']} Selected!", (0, 255, 195))
        else:
            price = spec["price"]
            if self.stats.coins >= price:
                self.stats.coins -= price
                self.stats.unlocked_holders.append(idx)
                self.stats.selected_holder = idx
                self.holder.set_holder_index(idx)
                self.stats.save_progress()
                self.set_toast(
                    f"{spec['title']} Unlocked & Selected!", (0, 255, 195)
                )
            else:
                self.set_toast(
                    f"Needs {price - self.stats.coins} more Coins!",
                    (255, 100, 110),
                )

    def _buy_bomb(self) -> None:
        """Purchase the standalone Board Eraser power-up ([F])."""
        if self.stats.has_bomb:
            self.set_toast(
                "Board Eraser already unlocked! Press [F] in game.",
                (250, 204, 21),
            )
            return
        if self.stats.coins >= self.ai_settings.bomb_price:
            self.stats.coins -= self.ai_settings.bomb_price
            self.stats.has_bomb = True
            self.stats.save_progress()
            self.set_toast("Board Eraser Unlocked! (Press [F])", (0, 255, 195))
        else:
            self.set_toast(
                f"Needs {self.ai_settings.bomb_price} Coins for Board Eraser!",
                (255, 100, 110),
            )

    def _buy_protect(self) -> None:
        """Purchase a standalone 20-second Shield charge ([E])."""
        if self.stats.coins >= self.ai_settings.protect_price:
            self.stats.coins -= self.ai_settings.protect_price
            self.stats.protect_count += 1
            self.stats.save_progress()
            self.set_toast(
                f"20s Shield Unlocked! ({self.stats.protect_count} charges)",
                (0, 255, 195),
            )
        else:
            self.set_toast(
                f"Needs {self.ai_settings.protect_price} Coins for Shield!",
                (255, 100, 110),
            )

    def draw(self) -> None:
        """Render the complete menu screen."""
        cx = self.screen_rect.centerx

        title_surf = self.title_font.render(
            "MATH BOARD DEFENDER — MAIN MENU", True, (240, 250, 245)
        )
        title_rect = title_surf.get_rect(centerx=cx, top=36)
        self.screen.blit(title_surf, title_rect)

        info_text = (
            f"Coins: {self.stats.coins}   |   "
            f"Score: {self.stats.score}   |   "
            f"Max Score: {self.stats.max_score}"
        )
        info_surf = self.sub_header_font.render(
            info_text, True, (250, 204, 21)
        )
        info_rect = info_surf.get_rect(centerx=cx, top=title_rect.bottom + 14)
        self.screen.blit(info_surf, info_rect)

        for idx, rect in enumerate(self.card_rects):
            self._draw_holder_card(idx, rect)

        self._draw_sub_buttons()

        pygame.draw.rect(
            self.screen, (16, 155, 115), self.play_btn_rect, border_radius=12
        )
        play_surf = self.play_btn_font.render(
            "START GAME", True, (255, 255, 255)
        )
        self.screen.blit(
            play_surf, play_surf.get_rect(center=self.play_btn_rect.center)
        )

        footer_text = (
            "[TAB] Mode  |  [D] Difficulty  |  [Shift] Turbo 2x  |  "
            "[F] Eraser  |  [E] 20s Shield"
        )
        footer_surf = self.footer_font.render(
            footer_text, True, (215, 235, 225)
        )
        footer_rect = footer_surf.get_rect(
            centerx=cx, top=self.play_btn_rect.bottom + 24
        )
        self.screen.blit(footer_surf, footer_rect)

        if self.status_message and pygame.time.get_ticks() < self.status_expire_ms:
            toast_surf = self.toast_font.render(
                self.status_message, True, self.status_color
            )
            self.screen.blit(
                toast_surf,
                toast_surf.get_rect(centerx=cx, top=footer_rect.bottom + 14),
            )

    def _draw_holder_card(self, idx: int, rect: pygame.Rect) -> None:
        """Render an individual chalk holder skin card."""
        spec = HOLDER_CATALOG[idx]
        is_selected = self.stats.selected_holder == idx
        is_unlocked = idx in self.stats.unlocked_holders

        pygame.draw.rect(self.screen, (18, 40, 30), rect, border_radius=14)
        border_col = (0, 255, 195) if is_selected else (110, 145, 125)
        pygame.draw.rect(
            self.screen,
            border_col,
            rect,
            width=3 if is_selected else 2,
            border_radius=14,
        )

        img_box = pygame.Rect(0, 0, 74, 74)
        img_box.centerx = rect.centerx
        img_box.top = rect.top + 18
        pygame.draw.rect(self.screen, (12, 28, 20), img_box, border_radius=8)
        preview = self.holder.previews[idx]
        self.screen.blit(preview, preview.get_rect(center=img_box.center))

        name_surf = self.card_title_font.render(
            spec["title"], True, (240, 248, 255)
        )
        name_rect = name_surf.get_rect(
            centerx=rect.centerx, top=img_box.bottom + 14
        )
        self.screen.blit(name_surf, name_rect)

        sub_surf = self.card_sub_font.render(
            spec["subtitle"], True, (185, 210, 195)
        )
        sub_rect = sub_surf.get_rect(
            centerx=rect.centerx, top=name_rect.bottom + 8
        )
        self.screen.blit(sub_surf, sub_rect)

        if is_selected:
            status_text, status_col = "SELECTED", (0, 255, 195)
        elif is_unlocked:
            status_text, status_col = "UNLOCKED (Click to Select)", (250, 204, 21)
        else:
            status_text = f"{spec['price']} Coins (Click to Unlock)"
            status_col = (130, 190, 255)

        st_surf = self.card_status_font.render(status_text, True, status_col)
        self.screen.blit(
            st_surf, st_surf.get_rect(centerx=rect.centerx, bottom=rect.bottom - 18)
        )

    def _draw_sub_buttons(self) -> None:
        """Render the mode, difficulty, Board Eraser, and 20s Shield buttons."""
        # Mode toggle
        pygame.draw.rect(
            self.screen, (24, 52, 38), self.mode_btn_rect, border_radius=9
        )
        pygame.draw.rect(
            self.screen, (210, 235, 220), self.mode_btn_rect, width=2, border_radius=9
        )
        mode_txt = "Sideways" if self.sideways_mode else "Classic"
        m_surf = self.small_btn_font.render(mode_txt, True, (0, 255, 195))
        self.screen.blit(m_surf, m_surf.get_rect(center=self.mode_btn_rect.center))

        # Difficulty toggle
        diff_colors = {
            "easy": (74, 222, 128),
            "medium": (250, 204, 21),
            "hard": (255, 100, 110),
        }
        diff_col = diff_colors.get(self.stats.difficulty, (250, 204, 21))
        pygame.draw.rect(
            self.screen, (24, 52, 38), self.diff_btn_rect, border_radius=9
        )
        pygame.draw.rect(
            self.screen, diff_col, self.diff_btn_rect, width=2, border_radius=9
        )
        diff_label = DIFFICULTY_PROFILES[self.stats.difficulty]["label"]
        d_surf = self.small_btn_font.render(f"Level: {diff_label}", True, diff_col)
        self.screen.blit(d_surf, d_surf.get_rect(center=self.diff_btn_rect.center))

        # Board Eraser button
        pygame.draw.rect(
            self.screen, (24, 52, 38), self.bomb_btn_rect, border_radius=9
        )
        pygame.draw.rect(
            self.screen, (110, 145, 125), self.bomb_btn_rect, width=2, border_radius=9
        )
        bomb_txt = (
            "Board Eraser Ready — [F]"
            if self.stats.has_bomb
            else f"Buy Board Eraser — {self.ai_settings.bomb_price} Coins"
        )
        b_col = (0, 255, 195) if self.stats.has_bomb else (215, 235, 225)
        b_surf = self.small_btn_font.render(bomb_txt, True, b_col)
        self.screen.blit(b_surf, b_surf.get_rect(center=self.bomb_btn_rect.center))

        # 20s Shield button
        pygame.draw.rect(
            self.screen, (24, 52, 38), self.protect_btn_rect, border_radius=9
        )
        pygame.draw.rect(
            self.screen, (110, 145, 125), self.protect_btn_rect, width=2, border_radius=9
        )
        prot_txt = f"Buy 20s Shield — {self.ai_settings.protect_price} Coins ([E])"
        if self.stats.protect_count > 0:
            prot_txt += f" [{self.stats.protect_count}]"
        p_col = (0, 255, 195) if self.stats.protect_count > 0 else (215, 235, 225)
        p_surf = self.small_btn_font.render(prot_txt, True, p_col)
        self.screen.blit(p_surf, p_surf.get_rect(center=self.protect_btn_rect.center))
