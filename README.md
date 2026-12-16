# Math Board Defender (Stage 2)

An interactive educational arcade math game built with **Python** and **Pygame**, extending the Object-Oriented Programming (OOP) principles of Eric Matthes's *Python Crash Course* (Chapters 11–14). Players solve arithmetic expressions on a chalkboard and fire chalk sticks at the matching number targets while avoiding wrong answers.

---

## Project Management Board
* **Public Trello Board:** https://trello.com/invite/b/6b1d36f813019bb807dd144c/ATTI7be51ae9a3be311ab155a3793f6ad976F48A185C/math-defender
---

## Key Features
* **Three Difficulty Levels (`[D]`):** *Easy* (`+`, `-`), *Medium* (`+`, `-`, `×`, `÷`), and *Hard* (larger numbers and parenthesized expressions).
* **Two Orientation Modes (`[TAB]`):** Switch between **Classic Mode** (vertical shooting) and **Sideways Mode** (horizontal shooting).
* **Tactical Power-Ups & Shop:**
  * **20s Shield (`[E]`):** Protects against life loss for 20 seconds.
  * **Board Eraser (`[F]`):** Removes up to 3 wrong targets on screen (15-second cooldown).
  * **Unlockable Skins:** *Classic Chalk Tray*, *Cobalt Chalk Box*, and *Golden Chalk Set* (`+4` extra lives).
* **Persistent Progress (`save_data.json`):** Automatically saves score, high score, coins, difficulty, and unlocked items.
* **Sprite-Composed HUD & Synthesized Audio:** Custom digit/operator sprites (`assets/digits/`) and procedural WAV sound effects.

---

## Repository Structure

```text
math_board_defender/
├── math_defender.py           # Main 60 FPS game loop
├── settings.py                # Screen config, difficulty profiles, sprite cleaner, audio
├── chalk_holder.py            # Player chalk holder skins and sub-pixel movement
├── chalk.py                   # Chalk projectile and writing trail effect
├── target.py                  # Drifting number circle targets
├── game_stats.py              # Math generator, wave queue, and JSON save/load
├── game_functions.py          # Event handling, collisions, shield, and eraser bomb
├── menu.py                    # Main menu, skin shop, and power-up store
├── scoreboard.py              # Top math box and HUD indicators
├── save_data.json             # Persistent player progress
├── assets/                    # Sprites (bg, chalk, chalk_holder, digits, target) & music
├── tests/
│   └── test_math_defender.py  # Automated unittest suite (Chapter 11)
├── docs/
│   ├── chapter11_summary.md   # Chapter 11 summary and test plan
│   ├── scenario_document.md   # Scenario design, player guide, and Bloom's Taxonomy
│   └── project_plan.md        # Team roles, resource plan, and milestones
├── requirements.txt           # Project dependencies
├── .gitignore                 # Ignored cache and local files
└── README.md                  # Project overview and setup instructions