"""
Main Menu — launch your Pygame mini games.

Games:
- Catch the Falling Stars
- Mini Snake
- Math Quiz Rush

Use Up/Down to select and Enter to launch.
Press Esc to quit.

Organized with functions and comments; runs at 60 FPS.
"""

import pygame
import importlib
import os


# -----------------------------
# Configuration / Constants
# -----------------------------
WIDTH, HEIGHT = 640, 480
FPS = 60

BG_COLOR = (16, 18, 30)
ACCENT_COLOR = (120, 200, 255)
TEXT_COLOR = (240, 240, 240)
HIGHLIGHT_COLOR = (255, 220, 120)

# Label for the help item shown after the games list
HELP_LABEL = "How to Play & Navigate"


def get_games_list() -> list[tuple[str, str]]:
    """Discover available game modules in the 'games' directory.

    Returns a list of (label, module_name) tuples. Uses friendly labels for known
    modules and generates title-cased labels for others.
    """
    base_dir = os.path.join(os.path.dirname(__file__), "games")
    items: list[tuple[str, str]] = []

    # Friendly names for known modules
    friendly: dict[str, str] = {
        "catch_the_stars": "Catch the Falling Stars",
        "mini_snake": "Mini Snake",
        "math_quiz_rush": "Math Quiz Rush",
    }

    if os.path.isdir(base_dir):
        for name in os.listdir(base_dir):
            if not name.endswith(".py"):
                continue
            if name.startswith("__"):
                continue
            module = os.path.splitext(name)[0]
            label = friendly.get(module) or module.replace("_", " ").title()
            items.append((label, module))

    # Fallback: if no items found, use friendly defaults
    if not items:
        items = [(label, module) for module, label in friendly.items()]

    # Sort by label for stable ordering
    items.sort(key=lambda x: x[0])
    return items


# -----------------------------
# Helper Functions
# -----------------------------
def setup_menu_graphics():
    """Initialize Pygame display and fonts for the menu."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Game Menu")
    clock = pygame.time.Clock()
    title_font = pygame.font.Font(None, 52)
    item_font = pygame.font.Font(None, 36)
    info_font = pygame.font.Font(None, 28)
    return screen, clock, title_font, item_font, info_font


def draw_menu(screen, title_font, item_font, info_font, selected_index, games_list):
    """Render the menu items and basic UI."""
    screen.fill(BG_COLOR)

    # Title
    title_surf = title_font.render("Select a Game", True, ACCENT_COLOR)
    screen.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 60))

    # Items
    start_y = 150
    spacing = 48
    for i, (label, _) in enumerate(games_list):
        color = HIGHLIGHT_COLOR if i == selected_index else TEXT_COLOR
        surf = item_font.render(label, True, color)
        x = WIDTH // 2 - surf.get_width() // 2
        y = start_y + i * spacing
        screen.blit(surf, (x, y))

    # Help item (appears after games)
    help_index = len(games_list)
    help_color = HIGHLIGHT_COLOR if selected_index == help_index else TEXT_COLOR
    help_surf = item_font.render(HELP_LABEL, True, help_color)
    help_x = WIDTH // 2 - help_surf.get_width() // 2
    help_y = start_y + help_index * spacing
    screen.blit(help_surf, (help_x, help_y))

    # Instructions
    info_surf = info_font.render("Up/Down select • Enter launch/help • Esc quit", True, TEXT_COLOR)
    screen.blit(info_surf, (WIDTH // 2 - info_surf.get_width() // 2, HEIGHT - 40))


def draw_help(screen, title_font, info_font, games_list):
    """Render a help/instructions screen covering navigation and basic gameplay."""
    screen.fill(BG_COLOR)

    # Header
    title_surf = title_font.render("How to Play & Navigate", True, ACCENT_COLOR)
    screen.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 40))

    # Available games list
    list_header = info_font.render("Available Games:", True, TEXT_COLOR)
    screen.blit(list_header, (40, 110))
    y = 140
    for label, _ in games_list:
        surf = info_font.render(f" • {label}", True, TEXT_COLOR)
        screen.blit(surf, (40, y))
        y += 24

    # General instructions and per-game tips
    lines = [
        "Menu Navigation:",
        " • Up/Down: select item",
        " • Enter: launch game / open help",
        " • Esc: quit",
        "",
        "Universal In-Game Controls:",
        " • P: Pause / Resume",
        " • R: Restart",
        " • Esc: Quit to menu",
        "",
        "Catch the Falling Stars:",
        " • Left/Right to move the bucket",
        " • Catch stars to score. 3 misses = game over",
        "",
        "Mini Snake:",
        " • Arrow keys to steer",
        " • Eat apples to grow; avoid biting yourself",
        "",
        "Math Quiz Rush:",
        " • Type the answer and press Enter",
        " • Backspace deletes last character; beat the timer",
        "",
        "Press Esc, Backspace, Enter, or Space to return",
    ]

    spacing = 28
    for text in lines:
        surf = info_font.render(text, True, TEXT_COLOR)
        screen.blit(surf, (40, y))
        y += spacing


def launch_game(module_name: str):
    """Quit the menu's Pygame, run the selected game, then reinitialize the menu."""
    # Cleanly close current display before launching a game module
    pygame.quit()

    # Import and run the game's main entry point.
    # Try 'games.<module>' first (when menu is at project root),
    # then fall back to bare module (when menu is inside the 'games' folder).
    try:
        mod = importlib.import_module(f"games.{module_name}")
    except ImportError:
        mod = importlib.import_module(module_name)
    if hasattr(mod, "main"):
        mod.main()
    else:
        raise RuntimeError(f"Module '{module_name}' has no main() function.")


def main():
    """Run the menu loop at a steady 60 FPS."""
    screen, clock, title_font, item_font, info_font = setup_menu_graphics()
    selected_index = 0
    running = True
    show_help = False
    games_list = get_games_list()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if show_help:
                    if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_RETURN, pygame.K_SPACE):
                        show_help = False
                else:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key in (pygame.K_UP, pygame.K_w):
                        # Include help item in selection cycling
                        selected_index = (selected_index - 1) % (len(games_list) + 1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        selected_index = (selected_index + 1) % (len(games_list) + 1)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if selected_index == len(games_list):
                            # Open help screen
                            show_help = True
                        else:
                            # Launch selected game and then rebuild the menu graphics when it returns
                            module_name = games_list[selected_index][1]
                            try:
                                launch_game(module_name)
                            except Exception as e:
                                # Reinitialize and show an error message briefly
                                screen, clock, title_font, item_font, info_font = setup_menu_graphics()
                                msg = f"Error launching: {e}"
                                err_surf = info_font.render(msg, True, (255, 100, 100))
                                screen.fill(BG_COLOR)
                                screen.blit(err_surf, (WIDTH // 2 - err_surf.get_width() // 2, HEIGHT // 2))
                                pygame.display.flip()
                                pygame.time.delay(1200)
                            else:
                                # Game finished; reinitialize menu display
                                screen, clock, title_font, item_font, info_font = setup_menu_graphics()
                                selected_index = 0
                                games_list = get_games_list()

        if show_help:
            draw_help(screen, title_font, info_font, games_list)
        else:
            draw_menu(screen, title_font, item_font, info_font, selected_index, games_list)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()


# ---------------------------------------------------------
# Windows Installation and Run Instructions (short version)
# ---------------------------------------------------------
# 1) Install Pygame:
#    pip install pygame
#
# 2) Run the menu:
#    python main_menu.py
#
# Then choose a game with Up/Down and press Enter.