"""Automated unit tests for Math Board Defender core mechanics."""

import os
import sys
import unittest
import pygame

# Allow importing modules from the project root directory
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from settings import Settings
from game_stats import GameStats
from target import NumberTarget


class TestMathBoardDefender(unittest.TestCase):
    """Unit test suite for Math Board Defender game logic."""

    def setUp(self) -> None:
        """Initialize shared game objects before each test method runs."""
        pygame.init()
        self.ai_settings = Settings()
        self.screen = pygame.display.set_mode(
            (self.ai_settings.screen_width, self.ai_settings.screen_height)
        )
        self.stats = GameStats(self.ai_settings)

    def test_increase_speed_scales_values(self) -> None:
        """Test 1: Verify target and chalk speeds increase when leveling up."""
        old_target_speed = self.ai_settings.target_fall_speed
        old_chalk_speed = self.ai_settings.chalk_speed_factor
        self.ai_settings.increase_speed()
        self.assertGreater(self.ai_settings.target_fall_speed, old_target_speed)
        self.assertGreater(self.ai_settings.chalk_speed_factor, old_chalk_speed)

    def test_start_new_round_resets_lives_and_level(self) -> None:
        """Test 2: Verify starting a new round resets lives and level to defaults."""
        self.stats.holders_left = 1
        self.stats.level = 5
        self.stats.start_new_round(bonus_lives=0)
        self.assertEqual(self.stats.holders_left, self.ai_settings.base_holder_limit)
        self.assertEqual(self.stats.level, 1)

    def test_target_stays_within_screen_bounds(self) -> None:
        """Test 3: Verify a falling target reverses direction at the left screen edge."""
        target = NumberTarget(self.ai_settings, self.screen, number=10, sideways=False)
        target.x = 5.0
        target.vx = -2.0
        target.update()
        self.assertGreaterEqual(target.rect.left, 12)
        self.assertGreater(target.vx, 0)

    def test_math_problem_generates_five_candidates_with_answer(self) -> None:
        """Test 4: Verify each math problem queues 5 candidates with 1 correct answer."""
        self.stats.generate_math_problem(append=False)
        self.assertEqual(len(self.stats.candidate_queue), 5)
        answers = [num for num, is_corr in self.stats.candidate_queue if is_corr]
        self.assertEqual(answers, [self.stats.math_answer])


if __name__ == "__main__":
    unittest.main()
