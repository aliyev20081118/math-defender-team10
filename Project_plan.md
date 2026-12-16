# Project Management & Resource Plan

**Project:** Math Board Defender (Stage 2)  
**Deadline:** December 20, 2026 (23:59)  
**Tech Stack:** Python 3.10+, Pygame 2.5+, OpenCV (`cv2`), GitHub, Trello  

---

## 1. Team Roles & Responsibilities

| # | Team Member | Role | Assigned Code Modules | Assigned Docs & Tools |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Ibrahim Aliyev** | System Architect & Team Leader | `math_defender.py`, `settings.py` | `docs/project_plan.md`, `README.md`, `requirements.txt`, `.gitignore`, Trello Board |
| **2** | **Elchin Abdurahimov** | Gameplay & Collision Engineer | `game_functions.py` | `docs/scenario_document.md` (Section II: Player Guide) |
| **3** | **Ismat Qurbanov** | Player & Projectile Physics Developer | `chalk_holder.py`, `chalk.py` | `assets/` (chalk/holder sprites, digits, custom audio) |
| **4** | **Umid Aliyev** | Math Engine & Scenario Designer | `game_stats.py`, `save_data.json`, `menu.py` | `docs/scenario_document.md` (Sections I & III: Scenario & Bloom) |
| **5** | **Safar Garayev** | UI/HUD & QA Test Engineer | `scoreboard.py`, `target.py` | `tests/test_math_defender.py`, `docs/chapter11_summary.md` |

---

## 2. Resource Plan

### Human Resources
* **Team Structure:** 5 Computer Engineering students working in parallel on modular components.
* **Weekly Workload:** 4–6 hours per member covering development, unit testing, documentation, and peer review.
* **Collaboration Workflow:** GitHub feature branches (`main` + dedicated `feature/*` branches) integrated via Pull Requests and tracked on a public Trello board (`To Do`, `In Progress`, `Review`, `Done`).

### Technical Resources
* **Runtime & Libraries:** Python 3.10+, `pygame>=2.5.0`, `opencv-python>=4.8.0` (for background video rendering).
* **Project Management & VCS:** GitHub repository and Public Trello Board.

---

## 3. Project Schedule & Milestones

| Milestone | Target Date | Responsible | Hours / Member | Deliverable |
| :--- | :--- | :--- | :--- | :--- |
| **1. Core Architecture & Physics** | Dec 12, 2026 | Ibrahim Aliyev & Ismat Qurbanov | 5 hrs | 60 FPS loop, sprite cleaner, audio synthesis, chalk/holder physics |
| **2. Gameplay, Math Engine & HUD** | Dec 15, 2026 | Elchin Abdurahimov, Umid Aliyev & Safar Garayev | 6 hrs | Collisions, Easy/Medium/Hard generator, JSON save, HUD scoreboard |
| **3. Scenario & Chapter 11 Docs** | Dec 17, 2026 | Elchin Abdurahimov, Umid Aliyev & Safar Garayev | 5 hrs | `docs/scenario_document.md`, `docs/chapter11_summary.md`, `unittest` suite |
| **4. Final Integration & QA Audit** | Dec 19, 2026 | Whole Team (Lead: Ibrahim Aliyev) | 3 hrs | PR merges to `main`, `python -m unittest` passing, final Trello check |
