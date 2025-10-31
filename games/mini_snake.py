"""
Mini Snake Game — tiny grid, classic feel, fewer rules.

Features:
- Arrow keys to move the snake.
- Wrap-around edges to keep it simple and fun.
- Eat apples to grow and increase score.
- Self-collision triggers game over.
- Restart with R, quit with Esc.

Organized with functions and comments; runs at 60 FPS.
"""

import random
import pygame
import os
from typing import List, Tuple


# -----------------------------
# Configuration / Constants
# -----------------------------
WIDTH, HEIGHT = 480, 480
FPS = 60

# Grid setup (tiny grid)
GRID_COLS = 20
GRID_ROWS = 20
CELL_SIZE = WIDTH // GRID_COLS  # Assumes WIDTH == HEIGHT for simplicity

# Movement speed in ticks per second (grid steps), managed by timer events
SNAKE_SPEED_TPS = 7  # lower = slower movement
TICK_INTERVAL_MS = int(1000 / SNAKE_SPEED_TPS)

# Colors
BG_COLOR = (12, 12, 12)
SNAKE_HEAD_COLOR = (60, 220, 100)
SNAKE_BODY_COLOR = (40, 160, 80)
APPLE_COLOR = (230, 70, 70)
TEXT_COLOR = (240, 240, 240)
GAME_OVER_TEXT_COLOR = (255, 90, 90)

# Audio assets
ASSETS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, "mini_snake_assets"))
EAT_SOUND_FILE = "Yoshi Mlem - Sound Effect (HD).mp3"
EAT_SOUND_VOLUME = 0.6


# -----------------------------
# Helper Functions
# -----------------------------
def init_game_state() -> tuple[List[Tuple[int, int]], Tuple[int, int], Tuple[int, int], int, bool]:
    """Initialize snake, direction, apple, score, and game_over state."""
    # Start snake centered and moving right
    start_col = GRID_COLS // 2
    start_row = GRID_ROWS // 2
    snake: List[Tuple[int, int]] = [(start_col - 1, start_row), (start_col, start_row)]
    direction = (1, 0)  # moving right
    apple = spawn_apple(snake)
    score = 0
    game_over = False
    return snake, direction, apple, score, game_over


def spawn_apple(snake: List[Tuple[int, int]]) -> Tuple[int, int]:
    """Return a random apple cell not occupied by the snake."""
    snake_set = set(snake)
    free_cells = [(c, r) for c in range(GRID_COLS) for r in range(GRID_ROWS) if (c, r) not in snake_set]
    return random.choice(free_cells) if free_cells else (0, 0)


def handle_input_change_direction(direction: Tuple[int, int], key: int) -> Tuple[int, int]:
    """Return a new direction based on arrow key input, disallow instant reverse."""
    dx, dy = direction
    if key == pygame.K_LEFT and dx != 1:
        return (-1, 0)
    if key == pygame.K_RIGHT and dx != -1:
        return (1, 0)
    if key == pygame.K_UP and dy != 1:
        return (0, -1)
    if key == pygame.K_DOWN and dy != -1:
        return (0, 1)
    return direction


def step_snake(
    snake: List[Tuple[int, int]],
    direction: Tuple[int, int],
    apple: Tuple[int, int],
) -> tuple[List[Tuple[int, int]], Tuple[int, int], bool, bool]:
    """
    Advance the snake one grid step with wrap-around edges.
    Returns (new_snake, new_apple, ate_apple, self_hit).
    """
    head_c, head_r = snake[-1]
    dx, dy = direction

    # Wrap-around edges
    new_head = ((head_c + dx) % GRID_COLS, (head_r + dy) % GRID_ROWS)

    # Determine if eating apple; if not, remove tail
    ate_apple = new_head == apple
    new_snake = snake.copy()
    new_snake.append(new_head)
    if not ate_apple:
        new_snake.pop(0)

    # Check self-collision (head matches any body cell except the tail that was just removed)
    body = set(new_snake[:-1])
    self_hit = new_head in body

    # If apple eaten, respawn new apple
    new_apple = apple
    if ate_apple:
        new_apple = spawn_apple(new_snake)

    return new_snake, new_apple, ate_apple, self_hit


def draw_grid_game(
    screen: pygame.Surface,
    snake: List[Tuple[int, int]],
    apple: Tuple[int, int],
    score: int,
    font: pygame.font.Font,
    game_over: bool,
    paused: bool = False,
) -> None:
    """Render background, snake, apple, score, game-over, and paused overlay."""
    screen.fill(BG_COLOR)

    # Draw apple
    ax, ay = apple
    apple_rect = pygame.Rect(ax * CELL_SIZE, ay * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pygame.draw.rect(screen, APPLE_COLOR, apple_rect, border_radius=6)

    # Draw snake body and head
    for i, (cx, cy) in enumerate(snake):
        rect = pygame.Rect(cx * CELL_SIZE, cy * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        color = SNAKE_HEAD_COLOR if i == len(snake) - 1 else SNAKE_BODY_COLOR
        pygame.draw.rect(screen, color, rect, border_radius=6)

    # Score text
    score_surf = font.render(f"Score: {score}", True, TEXT_COLOR)
    screen.blit(score_surf, (10, 10))

    # Game over message
    if game_over:
        title_font = pygame.font.Font(None, 48)
        over_surf = title_font.render("Game Over!", True, GAME_OVER_TEXT_COLOR)
        info_surf = font.render("Press R to restart or Esc to quit", True, TEXT_COLOR)
        final_surf = font.render(f"Final Score: {score}", True, TEXT_COLOR)

        over_pos = (WIDTH // 2 - over_surf.get_width() // 2, HEIGHT // 2 - 60)
        final_pos = (WIDTH // 2 - final_surf.get_width() // 2, HEIGHT // 2)
        info_pos = (WIDTH // 2 - info_surf.get_width() // 2, HEIGHT // 2 + 40)
        screen.blit(over_surf, over_pos)
        screen.blit(final_surf, final_pos)
        screen.blit(info_surf, info_pos)
    elif paused:
        # Paused overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        screen.blit(overlay, (0, 0))
        title_font = pygame.font.Font(None, 48)
        pause_surf = title_font.render("Paused", True, TEXT_COLOR)
        info_surf = font.render("Press P to resume", True, TEXT_COLOR)
        pause_pos = (WIDTH // 2 - pause_surf.get_width() // 2, HEIGHT // 2 - 20)
        info_pos = (WIDTH // 2 - info_surf.get_width() // 2, HEIGHT // 2 + 20)
        screen.blit(pause_surf, pause_pos)
        screen.blit(info_surf, info_pos)


def main() -> None:
    """Entry point: initialize Pygame and run the main game loop at 60 FPS."""
    # Reduce audio latency with a smaller mixer buffer
    try:
        pygame.mixer.pre_init(44100, -16, 2, 256)
    except Exception:
        pass
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Mini Snake Game")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)

    # Audio: load apple-eat sound (graceful fallback if mixer or file fails)
    snd_eat = None
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        eat_path = os.path.join(ASSETS_DIR, EAT_SOUND_FILE)
        if os.path.isfile(eat_path):
            snd_eat = pygame.mixer.Sound(eat_path)
            snd_eat.set_volume(EAT_SOUND_VOLUME)
    except Exception:
        snd_eat = None

    # Game state
    snake, direction, apple, score, game_over = init_game_state()
    paused = False

    # Timer event for stepping the snake
    TICK_EVENT = pygame.USEREVENT + 2
    pygame.time.set_timer(TICK_EVENT, TICK_INTERVAL_MS)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_p:
                    paused = not paused
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN) and not game_over and not paused:
                    direction = handle_input_change_direction(direction, event.key)
                elif game_over and event.key == pygame.K_r:
                    # Reset game
                    snake, direction, apple, score, game_over = init_game_state()

            elif event.type == TICK_EVENT and not game_over and not paused:
                # Predict apple eat to trigger sound slightly earlier
                head_c, head_r = snake[-1]
                dx, dy = direction
                next_head = ((head_c + dx) % GRID_COLS, (head_r + dy) % GRID_ROWS)
                if snd_eat and next_head == apple:
                    snd_eat.play()
                snake, apple, ate, self_hit = step_snake(snake, direction, apple)
                if ate:
                    score += 1
                if self_hit:
                    game_over = True

        # Draw frame
        draw_grid_game(screen, snake, apple, score, font, game_over, paused)
        pygame.display.flip()

        clock.tick(FPS)  # steady 60 FPS

    pygame.quit()


if __name__ == "__main__":
    main()


# ---------------------------------------------------------
# Windows Installation and Run Instructions (short version)
# ---------------------------------------------------------
# 1) Install Pygame:
#    pip install pygame
#
# 2) Run the game:
#    python mini_snake.py