"""
Math Quiz Rush — answer fast as the timer ticks down.

Features:
- Big colorful math prompts with a visible countdown bar.
- Type your answer (digits/backspace), press Enter to submit.
- Increasing difficulty: larger numbers, more operations, less time per question.
- Score for correct answers; 3 misses (wrong or timeout) ends the game.
- Restart with R, quit with Esc.

Organized with functions and comments; runs at 60 FPS.
"""

import random
import colorsys
import pygame
import math
import os


# -----------------------------
# Configuration / Constants
# -----------------------------
WIDTH, HEIGHT = 640, 480
FPS = 60
COUNTDOWN_SECONDS = 3.0

MAX_MISSES = 3

# Colors
TEXT_COLOR = (240, 240, 240)
TIMER_BG = (30, 30, 40)
TIMER_FILL = (120, 220, 140)
MISS_COLOR = (255, 80, 80)
ASSETS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, "math_quiz_rush_assets"))
CORRECT_SOUND_FILE = "correct-6033.mp3"
WRONG_SOUND_FILE = "wrong-47985.mp3"
SOUND_VOLUME = 0.6


# -----------------------------
# Difficulty & Questions
# -----------------------------
def difficulty_params(score: int) -> tuple[list[str], int, float]:
    """Return (ops, max_n, time_limit_seconds) based on current score."""
    if score < 5:
        return (["+"], 9, 4.0)
    elif score < 10:
        return (["+", "-"], 20, 3.5)
    elif score < 15:
        return (["+", "-", "*"], 12, 3.0)
    elif score < 25:
        return (["+", "-", "*"], 20, 2.5)
    else:
        return (["+", "-", "*"], 30, 2.0)


def make_question(score: int) -> tuple[str, int, float]:
    """Generate a new question: returns (text, answer, time_limit)."""
    ops, max_n, time_limit = difficulty_params(score)
    op = random.choice(ops)
    a = random.randint(0, max_n)
    b = random.randint(0, max_n)

    if op == "+":
        ans = a + b
        text = f"{a} + {b} ="
    elif op == "-":
        # Keep non-negative for easier input
        hi, lo = max(a, b), min(a, b)
        ans = hi - lo
        text = f"{hi} - {lo} ="
    else:  # "*"
        # Keep multiplication moderate even at higher difficulty by limiting b
        b = random.randint(0, max(3, max_n // 2))
        ans = a * b
        text = f"{a} × {b} ="

    return text, ans, time_limit


# -----------------------------
# Rendering Helpers
# -----------------------------
def hsv_to_rgb_tuple(h: float, s: float, v: float) -> tuple[int, int, int]:
    """Convert HSV (0..1) to RGB tuple (0..255)."""
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(r * 255), int(g * 255), int(b * 255)

def load_sound(path: str, volume: float = 1.0):
    """Load a sound file and set volume; return None on failure."""
    try:
        snd = pygame.mixer.Sound(path)
        snd.set_volume(max(0.0, min(1.0, volume)))
        return snd
    except Exception:
        return None


def draw(
    screen: pygame.Surface,
    question_text: str,
    input_text: str,
    score: int,
    misses: int,
    time_left: float,
    time_limit: float,
    font_big: pygame.font.Font,
    font_small: pygame.font.Font,
    game_over: bool,
    question_age: float,
    paused: bool = False,
    countdown_active: bool = False,
    countdown_time_left: float = 0.0,
) -> None:
    """Render colorful background, question, input field, timer, and UI."""
    # Colorful background based on score and time
    hue = ((score * 0.07) + (max(0.0, time_left) / max(0.1, time_limit)) * 0.15) % 1.0
    bg = hsv_to_rgb_tuple(hue, 0.55, 0.25)
    screen.fill(bg)

    # Timer bar
    timer_rect_bg = pygame.Rect(10, 10, WIDTH - 20, 18)
    pygame.draw.rect(screen, TIMER_BG, timer_rect_bg, border_radius=9)
    fraction = max(0.0, min(1.0, time_left / max(0.001, time_limit)))
    timer_rect_fill = pygame.Rect(10, 10, int((WIDTH - 20) * fraction), 18)
    pygame.draw.rect(screen, TIMER_FILL, timer_rect_fill, border_radius=9)

    # Question text with a small "pop" scale at spawn
    pop_scale = 1.0 + max(0.0, 0.2 - question_age) * 1.2  # quick pop in first ~0.2s
    q_surf = font_big.render(question_text, True, TEXT_COLOR)
    q_w, q_h = int(q_surf.get_width() * pop_scale), int(q_surf.get_height() * pop_scale)
    q_surf = pygame.transform.smoothscale(q_surf, (q_w, q_h))
    q_pos = (WIDTH // 2 - q_w // 2, HEIGHT // 2 - q_h // 2 - 20)
    screen.blit(q_surf, q_pos)

    # Input text
    input_label = font_small.render("Answer:", True, TEXT_COLOR)
    input_surf = font_big.render(input_text or "_", True, TEXT_COLOR)
    screen.blit(input_label, (WIDTH // 2 - input_label.get_width() // 2, q_pos[1] + q_h + 10))
    screen.blit(input_surf, (WIDTH // 2 - input_surf.get_width() // 2, q_pos[1] + q_h + 40))

    # Score & misses
    score_surf = font_small.render(f"Score: {score}", True, TEXT_COLOR)
    screen.blit(score_surf, (10, 36))
    miss_surf = font_small.render(f"Misses: {misses}/{MAX_MISSES}", True, MISS_COLOR if misses else TEXT_COLOR)
    screen.blit(miss_surf, (WIDTH - miss_surf.get_width() - 10, 36))

    # Overlays: game over, countdown, or paused
    if game_over:
        title_font = pygame.font.Font(None, 54)
        over_surf = title_font.render("Game Over!", True, MISS_COLOR)
        final_surf = font_small.render(f"Final Score: {score}", True, TEXT_COLOR)
        info_surf = font_small.render("Press R to restart or Esc to quit", True, TEXT_COLOR)
        over_pos = (WIDTH // 2 - over_surf.get_width() // 2, HEIGHT // 2 - 60)
        final_pos = (WIDTH // 2 - final_surf.get_width() // 2, HEIGHT // 2)
        info_pos = (WIDTH // 2 - info_surf.get_width() // 2, HEIGHT // 2 + 30)
        screen.blit(over_surf, over_pos)
        screen.blit(final_surf, final_pos)
        screen.blit(info_surf, info_pos)
    elif countdown_active:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        screen.blit(overlay, (0, 0))

        title_font = pygame.font.Font(None, 54)
        big_font = pygame.font.Font(None, 96)
        count_value = max(1, int(math.ceil(countdown_time_left)))
        count_surf = big_font.render(str(count_value), True, TIMER_FILL)
        hdr_text = "Get Ready" if not paused else "Resuming"
        hdr_surf = title_font.render(hdr_text, True, TEXT_COLOR)
        info_surf = font_small.render("Game starts in...", True, TEXT_COLOR)
        count_pos = (WIDTH // 2 - count_surf.get_width() // 2, HEIGHT // 2 - 40)
        hdr_pos = (WIDTH // 2 - hdr_surf.get_width() // 2, HEIGHT // 2 - 100)
        info_pos = (WIDTH // 2 - info_surf.get_width() // 2, HEIGHT // 2 + 40)
        screen.blit(hdr_surf, hdr_pos)
        screen.blit(count_surf, count_pos)
        screen.blit(info_surf, info_pos)
    elif paused:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        screen.blit(overlay, (0, 0))
        title_font = pygame.font.Font(None, 54)
        pause_surf = title_font.render("Paused", True, TEXT_COLOR)
        info_surf = font_small.render("Press P to resume", True, TEXT_COLOR)
        pause_pos = (WIDTH // 2 - pause_surf.get_width() // 2, HEIGHT // 2 - 30)
        info_pos = (WIDTH // 2 - info_surf.get_width() // 2, HEIGHT // 2 + 10)
        screen.blit(pause_surf, pause_pos)
        screen.blit(info_surf, info_pos)


# -----------------------------
# Main Loop
# -----------------------------
def main() -> None:
    """Initialize Pygame and run the Math Quiz Rush at 60 FPS."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Math Quiz Rush")
    clock = pygame.time.Clock()
    font_big = pygame.font.Font(None, 72)
    font_small = pygame.font.Font(None, 32)

    # Audio: load correct/wrong sounds
    snd_correct = None
    snd_wrong = None
    try:
        # Initialize mixer if needed
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        correct_path = os.path.join(ASSETS_DIR, CORRECT_SOUND_FILE)
        wrong_path = os.path.join(ASSETS_DIR, WRONG_SOUND_FILE)
        snd_correct = load_sound(correct_path, SOUND_VOLUME)
        snd_wrong = load_sound(wrong_path, SOUND_VOLUME)
    except Exception:
        snd_correct = None
        snd_wrong = None

    # Game state
    score = 0
    misses = 0
    game_over = False
    input_text = ""
    paused = False
    countdown_active = True
    countdown_time = COUNTDOWN_SECONDS

    question_text, answer, time_limit = make_question(score)
    time_left = time_limit
    question_age = 0.0

    running = True
    while running:
        dt = clock.get_time() / 1000.0  # seconds since last frame
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_p:
                    if not paused:
                        paused = True
                    else:
                        # Start countdown to resume
                        countdown_active = True
                        countdown_time = COUNTDOWN_SECONDS
                elif game_over and event.key == pygame.K_r:
                    # Reset state
                    score = 0
                    misses = 0
                    game_over = False
                    input_text = ""
                    question_text, answer, time_limit = make_question(score)
                    time_left = time_limit
                    question_age = 0.0
                    countdown_active = True
                    countdown_time = COUNTDOWN_SECONDS
                elif not game_over and not paused and not countdown_active:
                    # Typing input
                    if event.key == pygame.K_BACKSPACE:
                        input_text = input_text[:-1]
                    elif event.key == pygame.K_RETURN:
                        if input_text:
                            try:
                                val = int(input_text)
                            except ValueError:
                                val = None
                            # Evaluate
                            if val is not None and val == answer:
                                score += 1
                                if snd_correct:
                                    snd_correct.play()
                            else:
                                misses += 1
                                if snd_wrong:
                                    snd_wrong.play()
                                if misses >= MAX_MISSES:
                                    game_over = True
                            # Next question
                            input_text = ""
                            if not game_over:
                                question_text, answer, time_limit = make_question(score)
                                time_left = time_limit
                                question_age = 0.0
                    else:
                        # Accept digits and optional leading minus
                        ch = event.unicode
                        if ch and (ch.isdigit() or (ch == "-" and input_text == "")):
                            input_text += ch

        # Update countdown
        if countdown_active:
            countdown_time -= dt
            if countdown_time <= 0:
                countdown_active = False
                if paused:
                    paused = False

        # Update timers
        if not game_over and not paused and not countdown_active:
            time_left -= dt
            question_age += dt
            if time_left <= 0:
                # Timeout counts as miss and move to next question
                misses += 1
                if snd_wrong:
                    snd_wrong.play()
                if misses >= MAX_MISSES:
                    game_over = True
                input_text = ""
                if not game_over:
                    question_text, answer, time_limit = make_question(score)
                    time_left = time_limit
                    question_age = 0.0

        # Render
        draw(
            screen,
            question_text,
            input_text,
            score,
            misses,
            time_left,
            time_limit,
            font_big,
            font_small,
            game_over,
            question_age,
            paused,
            countdown_active,
            countdown_time,
        )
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
# 2) Run the game:
#    python math_quiz_rush.py