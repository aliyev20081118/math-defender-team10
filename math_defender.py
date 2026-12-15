"""Main entry point for Math Board Defender."""

import pygame
from pygame.sprite import Group

from chalk_holder import ChalkHolder
import game_functions as gf
from game_stats import GameStats
from menu import GameMenu
from scoreboard import Scoreboard
from settings import Settings


def run_game() -> None:
    """Initialize pygame, game objects, and run the main 60 FPS loop."""
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()
    ai_settings = Settings()
    screen = pygame.display.set_mode(
        (ai_settings.screen_width, ai_settings.screen_height)
    )
    pygame.display.set_caption("Math Board Defender")
    clock = pygame.time.Clock()

    ai_settings.load_background()
    sounds = ai_settings.init_sounds()
    chalk_dust = gf.create_chalk_dust(ai_settings)

    stats = GameStats(ai_settings)
    holder = ChalkHolder(ai_settings, screen, stats.selected_holder)
    sb = Scoreboard(ai_settings, screen, stats, holder)
    menu = GameMenu(ai_settings, screen, stats, holder)

    chalks = Group()
    targets = Group()
    effects: list = []

    while True:
        gf.check_events(
            ai_settings,
            screen,
            stats,
            sb,
            menu,
            holder,
            targets,
            chalks,
            effects,
            sounds,
        )

        if stats.game_active:
            holder.update()
            gf.update_chalks(
                ai_settings,
                screen,
                stats,
                sb,
                holder,
                targets,
                chalks,
                effects,
                sounds,
            )
            gf.update_targets(
                ai_settings,
                screen,
                stats,
                sb,
                holder,
                targets,
                chalks,
                effects,
                sounds,
            )

        gf.update_screen(
            ai_settings,
            screen,
            stats,
            sb,
            menu,
            holder,
            targets,
            chalks,
            effects,
            chalk_dust,
        )
        clock.tick(60)


if __name__ == "__main__":
    run_game()
