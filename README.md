# Escape the Haunted House

> A terminal-based top-down puzzle adventure game featuring dungeon exploration, logic puzzles, and survival mechanics.

---

## How to Run

1. **Set your terminal to dark mode** — go to Profile → Settings → Appearance.
2. In the Ed portal, click **Open Terminal**.
3. Run the game:
   ```bash
   python main.py
   ```
4. Expand the terminal to **maximum resolution** and toggle the workspace into fullscreen for the best experience.
5. If the terminal minimizes on its own, exit and relaunch in a fresh terminal.

---

## Game Overview

Navigate a playable character through two explorable game maps filled with puzzle-based minigames. Completing each minigame earns you **stars** and progresses the story forward.

---

## Contents

### 1. Start & Exit Menu
An introduction screen where you can:
- `1` — Start a new game
- `2` — Exit the program

---

### 2. Transition Cutscenes
Animated cutscenes play between levels, providing story exposition and context for each upcoming objective.

---

### 3. Minigame I — The House
You're trapped inside a **randomly generated dungeon**. Find your way out by:
1. Locating the **Key** (`K`)
2. Entering the code at the **Glowing Terminal** (`P`)
3. Reaching the **Exit** (`E`)

| Symbol | Meaning         |
|--------|-----------------|
| `E`    | Exit            |
| `K`    | Key             |
| `P`    | Glowing Terminal|
| `C`    | Code Number     |

---

### 4. Minigame II — The Padlock
A broken 3-digit padlock blocks the house door. Crack the randomly generated code to escape.

- **10 attempts** total
- **1 hint** available (costs 1 attempt)
- Repeats are allowed in the code

---

### 5. Minigame III — The Forest
Escape into the forest and hunt for **keys** (`K`) to unlock **Gargoyle portals** (`G`) leading to bonus puzzles. Manage your stats carefully!

**Starting Stats:**
- 3 Hearts
- 100 Stamina (drains as you move; lose a heart when it hits zero)

**Power-Ups:**

| Symbol | Item          | Effect                                  |
|--------|---------------|-----------------------------------------|
| `A`    | Apple         | +30 Stamina                             |
| `S`    | Steroids      | Full stamina refill + 15 max health     |
| `+`    | Health Pack   | +1 Heart                                |
| `E`    | Energy Drink  | Freezes stamina drain for 15 seconds    |

**Obstacles:**

| Symbol | Obstacle    |
|--------|-------------|
| `T`    | Tree        |
| `~`    | Deep Water  |
| `#`    | Bush        |

**Win Condition:** Earn **2 stars** by completing both Gargoyle puzzles.

---

#### Gargoyle Puzzle A — Pattern Flash
A pattern of highlighted tiles flashes briefly on screen. After it disappears, recreate the pattern by entering row and column inputs. Match the original exactly to win a key.

#### Gargoyle Puzzle B — ASCII Blades
Launch knives at structures (`&`) under real gravity. Each level is procedurally generated with destructible blocks and falling physics. Score enough points across multiple levels to claim victory.

---

## AI Acknowledgement

The modules `mini2.py`, `game.py`, `mini3.py`, and the `mini4` files were developed with assistance from **GitHub Copilot** and **ChatGPT**. AI was used for general syntax checking and code generation, particularly in:
- Map generation algorithms (`mini2.py`, `game.py`)
- Gravity simulation (`mini4_physics.py`)
- ANSI color code systems (`mini4_renderer.py`)

All AI-generated code was critically reviewed, tested, and integrated by the authors. The final implementation and responsibility remain with the authors.
