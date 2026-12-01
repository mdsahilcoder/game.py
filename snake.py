
import pygame
import random
import math
import sys

pygame.init()

# ================= DISPLAY =================
WIDTH, HEIGHT = 1280, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("NEON SNAKE | Premium Arcade")

clock = pygame.time.Clock()

# ================= COLORS =================
BG = (7, 10, 25)
PANEL = (16, 23, 48)
CYAN = (0, 235, 220)
GREEN = (0, 255, 135)
PURPLE = (145, 85, 255)
PINK = (255, 65, 125)
WHITE = (240, 245, 255)
MUTED = (125, 145, 180)

# ================= FONTS =================
title_font = pygame.font.SysFont("arial", 40, bold=True)
font = pygame.font.SysFont("arial", 25, bold=True)
small = pygame.font.SysFont("arial", 17)
score_font = pygame.font.SysFont("arial", 55, bold=True)

# ================= GAME SETTINGS =================
CELL = 25
BOARD_W = 600
BOARD_H = 600

snake = [(12, 12), (11, 12), (10, 12)]
direction = (1, 0)
next_direction = (1, 0)

score = 0
high_score = 0
speed = 120

paused = False
game_over = False

# ================= BACKGROUND =================
stars = [
    [
        random.randint(0, 1800),
        random.randint(0, 1200),
        random.randint(1, 3)
    ]
    for _ in range(150)
]

def draw_background():
    screen.fill(BG)

    w, h = screen.get_size()

    # Decorative soft background shapes
    pygame.draw.circle(screen, (17, 17, 52), (w//5, h//3), 240)
    pygame.draw.circle(screen, (22, 15, 55), (w*4//5, h*2//3), 280)

    for x, y, size in stars:
        pygame.draw.circle(
            screen, (65, 95, 145),
            (x % w, y % h), size
        )

# ================= HELPERS =================
def text(txt, font_obj, color, x, y, center=False):
    image = font_obj.render(txt, True, color)

    if center:
        rect = image.get_rect(center=(x, y))
        screen.blit(image, rect)
    else:
        screen.blit(image, (x, y))

def rounded(rect, color, radius=18, border=None):
    pygame.draw.rect(
        screen, color, rect,
        border_radius=radius
    )

    if border:
        pygame.draw.rect(
            screen, border, rect,
            2, border_radius=radius
        )

def panel(rect):
    rounded(rect, PANEL, 20, (35, 55, 90))

# ================= LAYOUT =================
def get_layout():
    w, h = screen.get_size()

    board_size = min(600, h - 170, w - 390)
    board_size = max(300, board_size)

    cell = board_size // 24
    board_size = cell * 24

    total_width = board_size + 280
    start_x = max(25, (w - total_width) // 2)
    board_y = max(115, (h - board_size) // 2 + 25)

    return start_x, board_y, board_size, cell

# ================= FOOD =================
def new_food():
    while True:
        pos = (random.randrange(24), random.randrange(24))
        if pos not in snake:
            return pos

food = new_food()

# ================= PARTICLES =================
particles = []

def explode(x, y):
    for _ in range(25):
        angle = random.random() * math.pi * 2
        velocity = random.uniform(1, 5)

        particles.append([
            x, y,
            math.cos(angle) * velocity,
            math.sin(angle) * velocity,
            35
        ])

def update_particles():
    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 1

        if p[4] <= 0:
            particles.remove(p)
        else:
            pygame.draw.circle(
                screen, PURPLE,
                (int(p[0]), int(p[1])), 3
            )

# ================= HEADER =================
def draw_header():
    w, h = screen.get_size()

    text("NEON", title_font, CYAN, w//2 - 90, 22, True)
    text("SNAKE", title_font, WHITE, w//2 + 45, 22, True)

    text(
        "THE ULTIMATE ARCADE EXPERIENCE",
        small, MUTED, w//2, 70, True
    )

    pygame.draw.line(
        screen, (35, 55, 90),
        (30, 100), (w-30, 100), 2
    )

# ================= BOARD =================
def draw_board(x, y, size, cell):
    rect = pygame.Rect(x-12, y-12, size+24, size+24)

    panel(rect)

    # Board background
    pygame.draw.rect(
        screen, (8, 15, 33),
        (x, y, size, size),
        border_radius=8
    )

    # Grid
    for i in range(25):
        pygame.draw.line(
            screen, (19, 32, 55),
            (x+i*cell, y),
            (x+i*cell, y+size), 1
        )

        pygame.draw.line(
            screen, (19, 32, 55),
            (x, y+i*cell),
            (x+size, y+i*cell), 1
        )

# ================= SNAKE =================
def draw_snake(x, y, cell):
    for i, part in enumerate(snake):
        px = x + part[0]*cell
        py = y + part[1]*cell

        color = GREEN if i == 0 else (
            0, max(90, 220-i*2), max(70, 155-i)
        )

        rect = pygame.Rect(
            px+2, py+2, cell-4, cell-4
        )

        pygame.draw.rect(
            screen, color, rect,
            border_radius=max(4, cell//4)
        )

        if i == 0:
            # Eyes
            eye_y = py + cell//3

            pygame.draw.circle(
                screen, WHITE,
                (px+cell//3, eye_y), 2
            )

            pygame.draw.circle(
                screen, WHITE,
                (px+2*cell//3, eye_y), 2
            )

# ================= FOOD DRAW =================
def draw_food(x, y, cell):
    px = x + food[0]*cell + cell//2
    py = y + food[1]*cell + cell//2

    pulse = abs(math.sin(pygame.time.get_ticks()/180))

    radius = int(cell*0.28 + pulse*3)

    pygame.draw.circle(
        screen, (90, 25, 60),
        (px, py), radius+5
    )

    pygame.draw.circle(
        screen, PINK,
        (px, py), radius
    )

    pygame.draw.circle(
        screen, WHITE,
        (px-3, py-3), max(2, radius//4)
    )

# ================= DASHBOARD =================
def draw_dashboard(x, y):
    w, h = screen.get_size()

    px = x + 20
    py = y

    dashboard = pygame.Rect(
        px, py, 240, 360
    )

    panel(dashboard)

    text("GAME STATS", font, CYAN, px+22, py+22)

    pygame.draw.line(
        screen, (45, 65, 100),
        (px+20, py+65), (px+220, py+65), 1
    )

    text("YOUR SCORE", small, MUTED, px+22, py+90)
    text(str(score), score_font, GREEN, px+22, py+120)

    text("BEST SCORE", small, MUTED, px+22, py+205)
    text(str(high_score), font, PURPLE, px+22, py+235)

    text("SNAKE LENGTH", small, MUTED, px+22, py+285)
    text(str(len(snake)), font, CYAN, px+22, py+310)

    # Controls card
    controls = pygame.Rect(px, py+380, 240, 170)
    panel(controls)

    text("CONTROLS", font, CYAN, px+22, py+400)

    text("ARROWS   Move", small, WHITE, px+22, py+450)
    text("P             Pause", small, WHITE, px+22, py+480)
    text("R             Restart", small, WHITE, px+22, py+510)

# ================= OVERLAY =================
def draw_overlay(title, subtitle):
    w, h = screen.get_size()

    overlay = pygame.Surface((w, h), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    screen.blit(overlay, (0, 0))

    rect = pygame.Rect(w//2-220, h//2-125, 440, 250)
    panel(rect)

    text(title, title_font, PINK, w//2, h//2-65, True)
    text(subtitle, font, WHITE, w//2, h//2+5, True)
    text("PRESS R TO RESTART", small, CYAN, w//2, h//2+70, True)

# ================= RESET =================
def restart():
    global snake, direction, next_direction
    global score, speed, paused, game_over, food

    snake = [(12, 12), (11, 12), (10, 12)]
    direction = (1, 0)
    next_direction = (1, 0)

    score = 0
    speed = 120
    paused = False
    game_over = False
    food = new_food()
    particles.clear()

# ================= GAME LOOP =================
last_move = pygame.time.get_ticks()
running = True

while running:
    clock.tick(60)

    w, h = screen.get_size()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_UP and direction != (0, 1):
                next_direction = (0, -1)

            elif event.key == pygame.K_DOWN and direction != (0, -1):
                next_direction = (0, 1)

            elif event.key == pygame.K_LEFT and direction != (1, 0):
                next_direction = (-1, 0)

            elif event.key == pygame.K_RIGHT and direction != (-1, 0):
                next_direction = (1, 0)

            if event.key == pygame.K_p and not game_over:
                paused = not paused

            if event.key == pygame.K_r:
                restart()

    draw_background()
    draw_header()

    bx, by, board_size, cell = get_layout()

    draw_board(bx, by, board_size, cell)
    draw_dashboard(bx + board_size + 12, by)

    now = pygame.time.get_ticks()

    # Game logic
    if not paused and not game_over:

        if now - last_move >= speed:
            last_move = now

            direction = next_direction

            hx, hy = snake[0]

            new_head = (
                hx + direction[0],
                hy + direction[1]
            )

            ate = new_head == food

            body = snake if ate else snake[:-1]

            if (
                new_head[0] < 0 or
                new_head[0] >= 24 or
                new_head[1] < 0 or
                new_head[1] >= 24 or
                new_head in body
            ):
                game_over = True

                explode(
                    bx + hx*cell + cell//2,
                    by + hy*cell + cell//2
                )

            else:
                snake.insert(0, new_head)

                if ate:
                    score += 10
                    high_score = max(score, high_score)
                    speed = max(45, speed-2)
                    food = new_food()
                else:
                    snake.pop()

    # Draw game elements
    draw_food(bx, by, cell)
    draw_snake(bx, by, cell)
    update_particles()

    if paused:
        draw_overlay("PAUSED", "Game is on hold")

    if game_over:
        draw_overlay("GAME OVER", f"Score: {score}")

    pygame.display.flip()

pygame.quit()
sys.exit()
