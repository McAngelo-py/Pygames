"""
Catch the Falling Stars — a simple Pygame arcade game.

Mechanics:
- Move the player (a square) left/right with arrow keys.
- Stars fall from the top at random positions.
- Catch a star: score +1.
- Miss 3 stars: game over.

Code is organized with small functions and clear comments.
Runs at a steady 60 FPS.
"""

import random
import os
import pygame


# -----------------------------
# Configuration / Constants
# -----------------------------
WIDTH, HEIGHT = 480, 640
FPS = 60

PLAYER_SIZE = 60
PLAYER_SPEED = 6

STAR_SIZE = 20
STAR_SPEED = 3
SPAWN_INTERVAL_MS = 700
MAX_MISSES = 3

# Colors (R, G, B)
BG_COLOR = (15, 15, 35)
PLAYER_COLOR = (50, 180, 255)
STAR_COLOR = (255, 230, 90)
TEXT_COLOR = (240, 240, 240)
GAME_OVER_TEXT_COLOR = (255, 80, 80)


# -----------------------------
# Helper Functions
# -----------------------------
def create_player(screen_width: int, player_size: int) -> pygame.Rect:
    """Create and return the player rectangle centered near bottom of screen."""
    x = screen_width // 2 - player_size // 2
    y = HEIGHT - player_size - 16
    return pygame.Rect(x, y, player_size, player_size)


def move_player(keys: pygame.key.ScancodeWrapper, player: pygame.Rect, speed: int, screen_width: int) -> None:
    """Move player left/right according to arrow key input and clamp to screen."""
    if keys[pygame.K_LEFT]:
        player.x -= speed
    if keys[pygame.K_RIGHT]:
        player.x += speed

    # Clamp horizontal position so player stays onscreen
    if player.x < 0:
        player.x = 0
    if player.right > screen_width:
        player.right = screen_width


def create_star(screen_width: int, star_size: int) -> pygame.Rect:
    """Create a new star rect at a random x, starting just above the screen."""
    x = random.randint(0, screen_width - star_size)
    y = -star_size
    return pygame.Rect(x, y, star_size, star_size)


def update_stars_and_handle_collisions(
    stars: list[pygame.Rect],
    player: pygame.Rect,
    star_speed: int,
    screen_height: int,
    pop_sound: pygame.mixer.Sound | None = None,
) -> tuple[int, int]:
    """
    Move stars downward, check for catches and misses.

    Returns (caught, missed). Modifies the stars list (removes caught/missed ones).
    """
    caught = 0
    missed = 0
    new_stars: list[pygame.Rect] = []

    for star in stars:
        star.y += star_speed

        # Check collision with player
        if star.colliderect(player):
            caught += 1
            if pop_sound is not None:
                try:
                    pop_sound.play()
                except Exception as e:
                    # If for any reason playback fails, continue silently
                    print(f"Warning: Sound playback failed: {e}")
            continue  # don't keep this star

        # Check if star has fallen past the bottom
        if star.top > screen_height:
            missed += 1
            continue  # don't keep this star

        new_stars.append(star)

    stars[:] = new_stars
    return caught, missed


def draw(
    screen: pygame.Surface,
    player: pygame.Rect,
    stars: list[pygame.Rect],
    score: int,
    misses: int,
    font: pygame.font.Font,
    game_over: bool,
    player_img: pygame.Surface | None = None,
    star_img: pygame.Surface | None = None,
    paused: bool = False,
) -> None:
    """Render the entire frame: background, player, stars, UI text, and game-over."""
    screen.fill(BG_COLOR)

    # Draw player as image if available; otherwise fallback to rectangle
    if player_img is not None:
        screen.blit(player_img, player.topleft)
    else:
        pygame.draw.rect(screen, PLAYER_COLOR, player)

    # Draw stars: use image if available; otherwise rectangles
    for star in stars:
        if star_img is not None:
            screen.blit(star_img, star.topleft)
        else:
            pygame.draw.rect(screen, STAR_COLOR, star)

    # Draw score (top-left)
    score_surf = font.render(f"Score: {score}", True, TEXT_COLOR)
    screen.blit(score_surf, (10, 10))

    # Draw misses (top-right)
    misses_surf = font.render(f"Misses: {misses}/{MAX_MISSES}", True, TEXT_COLOR)
    screen.blit(misses_surf, (WIDTH - misses_surf.get_width() - 10, 10))

    # Game over message
    if game_over:
        title_font = pygame.font.Font(None, 48)
        over_surf = title_font.render("Game Over!", True, GAME_OVER_TEXT_COLOR)
        info_surf = font.render("Press R to restart or Esc to quit", True, TEXT_COLOR)
        final_surf = font.render(f"Final Score: {score}", True, TEXT_COLOR)

        # Center the messages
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


def load_scaled_image(image_path: str, size: tuple[int, int]) -> pygame.Surface | None:
    """Load an image and scale it to the given size. Return None on failure."""
    try:
        raw = pygame.image.load(image_path).convert_alpha()
        return pygame.transform.smoothscale(raw, size)
    except Exception as e:
        print(f"Warning: Could not load image '{image_path}': {e}")
        return None


def load_sound(sound_path: str, volume: float = 0.8) -> pygame.mixer.Sound | None:
    """Load a short sound effect and set its volume. Return None on failure."""
    try:
        snd = pygame.mixer.Sound(sound_path)
        snd.set_volume(max(0.0, min(1.0, volume)))
        return snd
    except Exception as e:
        print(f"Warning: Could not load sound '{sound_path}': {e}")
        return None


def main() -> None:
    """Entry point: initialize Pygame and run the main game loop at 60 FPS."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Catch the Falling Stars")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)

    # Create player and storage for stars
    player = create_player(WIDTH, PLAYER_SIZE)
    stars: list[pygame.Rect] = []

    # Score and miss tracking
    score = 0
    misses = 0
    game_over = False
    paused = False

    # Load image assets (bucket and star). If load fails, game uses rectangles.
    asset_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, "catch_the_Stars_assets"))
    bucket_path = os.path.join(asset_dir, "bucket_10931280.png")
    star_path = os.path.join(asset_dir, "star_616489.png")
    player_img = load_scaled_image(bucket_path, (PLAYER_SIZE, PLAYER_SIZE))
    star_img = load_scaled_image(star_path, (STAR_SIZE, STAR_SIZE))

    # Load pop sound for catching stars (safe fallback on failure)
    pop_sound = None
    try:
        if pygame.mixer.get_init() is None:
            pygame.mixer.init()
        pop_path = os.path.join(asset_dir, "pop-39222.mp3")
        pop_sound = load_sound(pop_path, volume=0.8)
    except Exception as e:
        print(f"Warning: Audio initialization failed: {e}")

    # Use a Pygame timer event to spawn stars periodically
    STAR_EVENT = pygame.USEREVENT + 1
    pygame.time.set_timer(STAR_EVENT, SPAWN_INTERVAL_MS)

    running = True
    while running:
        # --- Event handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_p:
                    paused = not paused
                if game_over and event.key == pygame.K_r:
                    # Reset the game state
                    score = 0
                    misses = 0
                    stars.clear()
                    player = create_player(WIDTH, PLAYER_SIZE)
                    game_over = False

            elif event.type == STAR_EVENT and not game_over and not paused:
                stars.append(create_star(WIDTH, STAR_SIZE))

        keys = pygame.key.get_pressed()

        # --- Update game state ---
        if not game_over and not paused:
            move_player(keys, player, PLAYER_SPEED, WIDTH)
            caught, missed = update_stars_and_handle_collisions(stars, player, STAR_SPEED, HEIGHT, pop_sound)
            score += caught
            misses += missed
            if misses >= MAX_MISSES:
                game_over = True

        # --- Render ---
        draw(screen, player, stars, score, misses, font, game_over, player_img, star_img, paused)
        pygame.display.flip()

        # Maintain 60 FPS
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
# 2) Run the game:
#    python catch_the_stars.py