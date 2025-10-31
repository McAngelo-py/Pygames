# Python Game — Mini Games Suite

This is a small collection of Pygame mini-games with a simple main menu and root-level assets. The menu auto-discovers games in the `games/` folder and provides a Help screen with navigation and controls.

## Quick Start (Windows)

- Install Python and Pygame: `pip install pygame`
- From the project root, run the menu:
  - `python main_menu.py`
  - Or: `python -m games.main_menu`
- Use Up/Down to select, Enter/Space to launch a game or open Help, Esc to quit.

## Folder Layout

- `games/` — all game modules (each has a `main()` entry point)
- `main_menu.py` — the menu; lists games dynamically and shows Help
- `catch_the_Stars_assets/` — images/sounds for Catch the Falling Stars
- `math_quiz_rush_assets/` — sounds for Math Quiz Rush
- `mini_snake_assets/` — sounds for Mini Snake

## Menu & Navigation

- Up/Down: move selection
- Enter/Space: launch game or open Help
- Esc: quit the menu
- Help screen lists available games and common controls

## Universal In‑Game Controls

- `P` — Pause / Resume (shows an overlay in all games)
- `R` — Restart
- `Esc` — Quit to menu

## Game Guides

### Catch the Falling Stars (`games/catch_the_stars.py`)

- Move left/right with arrow keys to catch falling stars.
- Score +1 per star caught; missing stars increases the miss count.
- Game over after `3` misses.
- If images fail to load, the game falls back to simple shapes.

### Mini Snake (`games/mini_snake.py`)

- Arrow keys to steer the snake on a grid.
- Eat apples to grow and increase your score.
- Avoid biting your own tail (self‑collision ends the game).
- Includes an apple‑eating sound effect (from `mini_snake_assets`).

### Math Quiz Rush (`games/math_quiz_rush.py`)

- A timed math quiz: type the answer and press Enter.
- Backspace deletes the last character; beat the timer for each question.
- Starts with a 3‑2‑1 countdown; also appears when resuming from Pause.
- Plays success and failure sounds (`math_quiz_rush_assets`).

## Assets

- Assets live in root folders alongside the menu to keep paths stable:
  - `catch_the_Stars_assets/`
  - `math_quiz_rush_assets/`
  - `mini_snake_assets/`
- Games load their assets using parent‑relative paths from within `games/`.
- Note: the folder name `catch_the_Stars_assets` includes a capital `S` in `Stars`.

## Add a New Game

1. Create a new file in `games/`, e.g. `my_new_game.py`.
2. Implement a top‑level `main()` function that initializes Pygame and runs your loop.
3. The menu will auto‑discover your file and list it. The label is generated from the file name (underscores → spaces, title‑cased). For a custom label, update the friendly name mapping in `main_menu.py`.

## Troubleshooting

- If you see `ModuleNotFoundError: No module named 'games'`:
  - Run from the project root: `python main_menu.py`.
  - Or ensure the working directory is the root when using `python -m games.main_menu`.
- Audio issues (no sound):
  - Some systems require audio device availability to initialize `pygame.mixer`.
  - Make sure volume is not muted and an output device is selected.
- Missing assets or images:
  - Confirm asset folder names and files exist as listed above.
  - Ensure you are running from the project root so relative paths resolve.

## Requirements

- Python 3.x
- `pygame` (`pip install pygame`)

Enjoy the games! If you want richer Help content (images or per‑game screenshots), consider adding small icons to each asset folder and extending the `draw_help` function in `main_menu.py` to render them.