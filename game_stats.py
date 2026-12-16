"""Persistent score, coins, difficulty modes, and continuous math problem generator module."""

import json
import os
import random
from settings import BASE_DIR, DIFFICULTY_PROFILES

SAVE_FILE = os.path.join(BASE_DIR, "save_data.json")
DIFFICULTY_ORDER = ["easy", "medium", "hard"]


class GameStats:
    """Track game statistics, save data, difficulty mode, and math question queues."""

    def __init__(self, ai_settings) -> None:
        """Load saved progress and initialize session state."""
        self.ai_settings = ai_settings
        self.game_active = False

        self.score = 0
        self.max_score = 0
        self.coins = 0
        self.unlocked_holders = [0]
        self.selected_holder = 0
        self.has_bomb = False
        self.protect_count = 0
        self.difficulty = "medium"

        self.holders_left = ai_settings.base_holder_limit
        self.level = 1
        self.targets_to_spawn = 0
        self.spawn_timer = 0
        self.protect_end_ms = 0
        self.last_bomb_ms = -999_999

        self.math_expression = ""
        self.math_answer = 0
        self.candidate_queue: list[tuple[int, bool]] = []
        self.solved_in_level = 0

        self.load_progress()
        self.generate_math_problem(append=False)

    def cycle_difficulty(self) -> str:
        """Switch to the next difficulty level (Easy -> Medium -> Hard)."""
        idx = DIFFICULTY_ORDER.index(self.difficulty)
        self.difficulty = DIFFICULTY_ORDER[(idx + 1) % len(DIFFICULTY_ORDER)]
        self.save_progress()
        return self.difficulty

    def generate_math_problem(self, append: bool = False) -> None:
        """Generate an arithmetic expression matching the chosen difficulty level."""
        if self.difficulty == "easy":
            op = random.choice(["+", "-"])
            if op == "+":
                a = random.randint(1, 20)
                b = random.randint(1, 20)
                ans = a + b
                self.math_expression = f"{a} + {b} = ?"
            else:
                a = random.randint(5, 25)
                b = random.randint(1, a)
                ans = a - b
                self.math_expression = f"{a} - {b} = ?"

        elif self.difficulty == "hard":
            op = random.choice(["+", "-", "*", "/", "paren"])
            if op == "+":
                a = random.randint(25, 150)
                b = random.randint(25, 150)
                ans = a + b
                self.math_expression = f"{a} + {b} = ?"
            elif op == "-":
                a = random.randint(40, 180)
                b = random.randint(15, a - 5)
                ans = a - b
                self.math_expression = f"{a} - {b} = ?"
            elif op == "*":
                a = random.randint(11, 35)
                b = random.randint(3, 12)
                ans = a * b
                self.math_expression = f"{a} × {b} = ?"
            elif op == "/":
                b = random.randint(4, 15)
                ans = random.randint(6, 25)
                a = b * ans
                self.math_expression = f"{a} ÷ {b} = ?"
            else:
                a = random.randint(4, 15)
                b = random.randint(3, 12)
                c = random.randint(2, 6)
                ans = (a + b) * c
                self.math_expression = f"({a} + {b}) × {c} = ?"

        else:
            # Medium difficulty
            op = random.choice(["+", "-", "*", "/"])
            if op == "+":
                a = random.randint(1, 100)
                b = random.randint(1, 100)
                ans = a + b
                self.math_expression = f"{a} + {b} = ?"
            elif op == "-":
                a = random.randint(10, 100)
                b = random.randint(1, a)
                ans = a - b
                self.math_expression = f"{a} - {b} = ?"
            elif op == "*":
                a = random.randint(2, 15)
                b = random.randint(2, 10)
                ans = a * b
                self.math_expression = f"{a} × {b} = ?"
            else:
                b = random.randint(2, 12)
                ans = random.randint(2, 15)
                a = b * ans
                self.math_expression = f"{a} ÷ {b} = ?"

        self.math_answer = ans

        distractors: set[int] = set()
        offsets = [-10, -8, -7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8, 10]
        while len(distractors) < 4:
            cand = ans + random.choice(offsets)
            if cand >= 0 and cand != ans:
                distractors.add(cand)

        candidates = [(ans, True)] + [(d, False) for d in distractors]
        random.shuffle(candidates)

        if append:
            self.candidate_queue.extend(candidates)
            if self.spawn_timer <= 0:
                self.spawn_timer = 20
        else:
            self.candidate_queue = candidates
            self.spawn_timer = 10

        self.targets_to_spawn = len(self.candidate_queue)

    def load_progress(self) -> None:
        """Load score, coins, difficulty, and unlocked items from save_data.json."""
        if not os.path.exists(SAVE_FILE):
            return

        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.score = int(data.get("score", 0))
            self.max_score = max(self.score, int(data.get("max_score", 0)))
            self.coins = int(data.get("coins", 0))
            self.unlocked_holders = list(data.get("unlocked_holders", [0]))
            if 0 not in self.unlocked_holders:
                self.unlocked_holders.append(0)
            self.selected_holder = int(data.get("selected_holder", 0))
            if self.selected_holder not in self.unlocked_holders:
                self.selected_holder = 0
            self.has_bomb = bool(data.get("has_bomb", False))
            self.protect_count = max(0, int(data.get("protect_count", 0)))
            saved_diff = str(data.get("difficulty", "medium")).lower()
            if saved_diff in DIFFICULTY_PROFILES:
                self.difficulty = saved_diff
        except (OSError, ValueError, TypeError):
            pass

    def save_progress(self) -> None:
        """Save current score, coins, difficulty, and shop unlocks to save_data.json."""
        self.max_score = max(self.max_score, self.score)
        data = {
            "score": self.score,
            "max_score": self.max_score,
            "coins": self.coins,
            "unlocked_holders": sorted(set(self.unlocked_holders)),
            "selected_holder": self.selected_holder,
            "has_bomb": self.has_bomb,
            "protect_count": self.protect_count,
            "difficulty": self.difficulty,
        }
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def start_new_round(self, bonus_lives: int = 0) -> None:
        """Start a new round while preserving cumulative score."""
        self.holders_left = self.ai_settings.base_holder_limit + bonus_lives
        self.level = 1
        self.solved_in_level = 0
        self.protect_end_ms = 0
        self.last_bomb_ms = -999_999
        self.generate_math_problem(append=False)
