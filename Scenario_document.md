# Game Scenario & Cognitive Design (`docs/scenario_document.md`)

**Project:** Math Board Defender (Stage 2)  
**Reference:** Eric Matthes — *Python Crash Course* (Chapters 12–14)  
**Scenario Title:** *Chalkboard Defense & Tactical Arithmetic Mode*

---

## I. Scenario Description & Technical Architecture

### 1. Goal
The player's goal is to solve the math problem shown at the top of the chalkboard (`GameStats.math_expression`) and shoot only the circle with the correct answer (`NumberTarget`) using chalk (`Chalk`). The player must avoid hitting wrong numbers and keep their lives (`holders_left`) while earning points (`score`), coins (`coins`), and advancing through waves (`level`).

---

### 2. Rules & Implementation
This scenario builds on Chapters 12–14 of *Python Crash Course* using the following classes and rules:

* **Continuous Math Waves (`GameStats.generate_math_problem` & `game_functions.next_math_wave`):**
  * At the start of each wave, a math expression (`+`, `-`, `×`, `÷`, or parentheses in Hard mode) is created based on the selected difficulty.
  * Using a `set`, the game creates **4 unique wrong answers (distractors)** close to the real answer and adds all 5 numbers to `candidate_queue`.
  * When the player hits the right answer, old numbers stay on the screen, `next_math_wave()` sets their `is_correct` flag to `False`, and new answer choices join the queue. Every **3 solved problems**, the wave `level` increases.
* **Lives & Penalties (`game_functions.holder_hit`):**
  * Shooting a wrong number, colliding with any number circle (`spritecollideany`), or letting the active correct answer escape off-screen reduces the player's lives by 1.
* **Shop, Skins & Tactical Power-Ups (`GameMenu`, `Settings`, `save_data.json`):**
  * **Coins & Skins (`HOLDER_CATALOG`):** Correct answers award points and coins. Gold-rimmed bonus targets (`is_coin_target`) give `+5` extra points and `+8` extra coins. Coins can unlock *Cobalt Chalk Box* (`150` coins) and *Golden Chalk Set* (`250` coins, `+4` extra lives). Progress is saved in `save_data.json`.
  * **20s Shield (`activate_protect` — `[E]` key):** Costs `100` coins. For `20` seconds, it blocks life loss if the player hits a wrong number or misses the correct one.
  * **Board Eraser (`activate_eraser_bomb` — `[F]` key):** Costs `200` coins to unlock permanently. With a `15`-second cooldown, it erases up to **3 wrong numbers** on screen.
* **Two Movement Modes (`ChalkHolder.reset_position` — `[TAB]` key):**
  * Players can switch between **Classic Mode** (vertical shooting from the bottom) and **Sideways Mode** (horizontal shooting from the left).

---

### 3. Decision Points
During gameplay, the player makes strategic choices instead of shooting blindly:

1. **Target Selection & Aiming:** Both new and leftover numbers move on screen at the same time (max `6` chalk shots allowed). The player must calculate the answer first and time their shot carefully so they do not hit a wrong circle.
2. **Bonus Risk vs. Safety:** Gold bonus targets (`is_coin_target`) give extra coins, but they may drift near wrong answers. The player must decide whether to chase the bonus or stay in a safe position.
3. **Power-Up Timing:** In fast waves, the player decides when to spend a **20s Shield (`[E]`)** or trigger the **Board Eraser (`[F]`)** to clear crowded wrong numbers.
4. **Shop Strategy:** The player chooses between buying cheap shields for immediate survival or saving `250` coins for the *Golden Chalk Set* (`+4` lives).

---

### 4. Difficulty Scaling
Difficulty increases in two ways:

* **Difficulty Profiles (`Settings.DIFFICULTY_PROFILES`):**
  * **Easy:** Addition and subtraction (`1–25`), fall speed `1.05`, `+10` points / `+2` coins.
  * **Medium:** Addition, subtraction, multiplication, and division (`1–100`), fall speed `1.35`, `+15` points / `+3` coins.
  * **Hard:** Larger numbers and parentheses like `(a + b) × c`, fall speed `1.75`, `+25` points / `+5` coins.
* **Wave Speed Scaling (`Settings.increase_speed`):**
  * Every 3 solved problems, `speedup_scale = 1.07` increases target speed, chalk speed, and holder speed by `7%`.

---

## II. Player Guide (1-Minute Quick Start)

### Objective
Solve the math equation inside the green box at the top of the screen and shoot **only the matching number circle**. Hitting a wrong number or letting the right answer escape costs 1 life.

### Controls

| Key | Action |
| :--- | :--- |
| **`←` `→`** *(Classic mode)* | Move chalk holder left and right |
| **`↑` `↓`** *(Sideways mode)* | Move chalk holder up and down |
| **`Shift`** *(Hold)* | **Turbo 2x** — double movement speed |
| **`Space`** | Fire chalk projectile |
| **`E`** | Activate **20-second Shield** (if purchased) |
| **`F`** | Use **Board Eraser** to remove 3 wrong numbers (15s cooldown) |
| **`TAB`** *(Menu)* | Switch between **Classic** and **Sideways** modes |
| **`D`** *(Menu)* | Change difficulty: **Easy → Medium → Hard** |
| **`P` / `Enter`** *(Menu)* | Start the game |
| **`ESC`** *(In-game)* | Save progress and return to Main Menu |
| **`Q`** | Save progress and quit |

### Quick Tips
1. **Solve before shooting:** Wrong hits cost a life.
2. **Collect coins:** Shoot gold-dotted circles to unlock skins and power-ups.
3. **Use Turbo (`Shift`):** Hold `Shift` to cross the board quickly when the right number appears on the far side.

---

## III. Cognitive Justification (Bloom's Taxonomy)

*Math Board Defender* supports higher-order thinking skills from **Bloom's Taxonomy**:

1. **Analyze:**
   * *In-Game Example:* Because `next_math_wave()` keeps old numbers on screen while spawning new choices (including close distractors like `±1` or `±2`), the player must analyze the board, separate active answers from leftover targets, and judge the target's sinusoidal (`sin`) movement path before firing.
2. **Evaluate:**
   * *In-Game Example:* When a complex problem appears in **Hard** mode (e.g., `(12 + 8) × 4 = ?`) while multiple targets approach the bottom edge, the player evaluates risk versus reward—deciding whether they have enough time to calculate and aim, or if they should spend a **20s Shield (`[E]`)** or **Board Eraser (`[F]`)** to protect their lives.
3. **Create:**
   * *In-Game Example:* Players design their own progression strategy across game modes (`Classic` vs. `Sideways`), difficulty levels, and shop upgrades—such as farming coins on *Easy/Medium* to unlock the `+4` life *Golden Chalk Set* before tackling *Hard* mode for maximum score.