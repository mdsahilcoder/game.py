

import pygame
import math
import sys

pygame.init()

# ---------------- SETTINGS ----------------
W, H = 1100, 650
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("HILL CLIMB RACING PRO")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (25, 28, 35)
GOLD = (255, 200, 30)
GREEN = (70, 190, 65)

font = pygame.font.SysFont("arial", 23, bold=True)
bigfont = pygame.font.SysFont("arial", 55, bold=True)

# ---------------- WORLD ----------------
def ground(x):
    return (
        465
        + math.sin(x * 0.003) * 65
        + math.sin(x * 0.008) * 23
        + math.sin(x * 0.0012) * 42
    )

# ---------------- GAME DATA ----------------
coins = [
    {"x": 500 + i * 260, "taken": False}
    for i in range(50)
]

fuels = [
    {"x": 1700 + i * 2200, "taken": False}
    for i in range(1000)
]

particles = []

def reset():
    global x, y, vx, vy, angle, angular
    global camera, fuel, score, game_over, wheel_spin

    x = 150.0
    y = ground(x) - 60
    vx = 0.0
    vy = 0.0
    angle = 0.0
    angular = 0.0

    camera = 0
    fuel = 1000
    score = 0
    wheel_spin = 0
    game_over = False

    for c in coins:
        c["taken"] = False

    for f in fuels:
        f["taken"] = False

reset()

# ---------------- DRAW HELPERS ----------------
def text(msg, x, y, color=WHITE, size=23):
    f = pygame.font.SysFont("arial", size, bold=True)
    screen.blit(f.render(str(msg), True, color), (x, y))

def world_to_screen(wx):
    return int(wx - camera)

def draw_background():
    screen.fill((95, 195, 255))

    # Sun
    pygame.draw.circle(screen, (255, 240, 145),
                       (900, 110), 55)

    # Distant mountains
    for i in range(8):
        mx = (i * 220 - int(camera * .16)) % 1500 - 150

        pygame.draw.polygon(
            screen, (110, 160, 165),
            [(mx, 480), (mx+120, 210), (mx+270, 480)]
        )

    # Clouds
    for i in range(6):
        cx = (i * 250 - int(camera * .08)) % 1250

        pygame.draw.circle(screen, WHITE, (cx, 100), 22)
        pygame.draw.circle(screen, WHITE, (cx+25, 90), 29)
        pygame.draw.circle(screen, WHITE, (cx+55, 105), 22)

def draw_ground():
    points = []

    for sx in range(0, W+6, 5):
        wx = camera + sx
        points.append((sx, int(ground(wx))))

    polygon = points + [(W, H), (0, H)]

    pygame.draw.polygon(screen, (70, 175, 55), polygon)

    pygame.draw.lines(
        screen, (170, 240, 95),
        False, points, 6
    )

    # Ground details
    for i in range(30):
        wx = camera + i * 60
        sx = world_to_screen(wx)

        if 0 <= sx < W:
            sy = int(ground(wx))
            pygame.draw.circle(
                screen, (45, 130, 40),
                (sx, sy+30), 3
            )

# ---------------- COINS ----------------
def draw_coins():
    for c in coins:
        if c["taken"]:
            continue

        sx = world_to_screen(c["x"])

        if -30 < sx < W+30:
            sy = int(ground(c["x"]) - 90)

            pygame.draw.circle(
                screen, (190, 125, 0),
                (sx+2, sy+3), 17
            )

            pygame.draw.circle(
                screen, GOLD, (sx, sy), 16
            )

            pygame.draw.circle(
                screen, (255, 240, 110),
                (sx, sy), 11, 3
            )

            text("$", sx-7, sy-12, WHITE, 19)

def draw_fuels():
    for f in fuels:
        if f["taken"]:
            continue

        sx = world_to_screen(f["x"])

        if -30 < sx < W+30:
            sy = int(ground(f["x"]) - 90)

            pygame.draw.rect(
                screen, (220, 40, 40),
                (sx-13, sy-19, 26, 37),
                border_radius=7
            )

            pygame.draw.rect(
                screen, WHITE,
                (sx-5, sy-11, 10, 20),
                border_radius=4
            )

            pygame.draw.rect(
                screen, (190, 30, 30),
                (sx-6, sy-24, 12, 6)
            )

# ---------------- CAR PHYSICS ----------------
def rotate_point(px, py):
    c = math.cos(angle)
    s = math.sin(angle)

    return (
        x + px*c - py*s,
        y + px*s + py*c
    )

def physics(gas, brake):
    global x, y, vx, vy, angle, angular
    global camera, fuel, score, wheel_spin
    global game_over

    if game_over:
        return

    # Acceleration
    if gas:
        vx += 0.19

    if brake:
        vx -= 0.23

    vx *= 0.993
    vx = max(-4, min(vx, 9))

    # Air rotation
    if gas:
        angular -= 0.0018

    if brake:
        angular += 0.0018

    # Gravity
    vy += 0.42

    x += vx
    y += vy
    angle += angular

    wheel_spin += vx * 0.035

    # Wheel suspension collision
    grounded = False
    total_penetration = 0
    contacts = 0
    slopes = []

    for wx in [-34, 34]:
        wheel_x, wheel_y = rotate_point(wx, 18)

        gy = ground(wheel_x)
        penetration = wheel_y + 17 - gy

        slope = (
            ground(wheel_x+5) -
            ground(wheel_x-5)
        ) / 10

        if penetration > 0:
            grounded = True
            contacts += 1
            total_penetration += penetration
            slopes.append(math.atan(slope))

    if grounded:
        correction = total_penetration / contacts

        y -= correction * 0.85

        if vy > 0:
            vy = 0

        # Smooth suspension and slope alignment
        if slopes:
            target = sum(slopes) / len(slopes)

            difference = (target-angle+math.pi) % (
                math.pi*2
            ) - math.pi

            angular += difference * 0.035
            angular *= 0.75
            angle += difference * 0.08

    else:
        angular *= 0.997

    # Fuel
    fuel -= 0.008 + abs(vx)*0.0015
    fuel = max(0, fuel)

    # Camera follows car
    camera = max(0, x - 260)

    # Coin collision - proper radius based detection
    for c in coins:
        if c["taken"]:
            continue

        cx = c["x"]
        cy = ground(cx) - 90

        dx = x - cx
        dy = y - cy

        # Car collection radius
        if dx*dx + dy*dy < 58*58:
            c["taken"] = True
            score += 1

            for i in range(12):
                particles.append([
                    world_to_screen(cx),
                    cy-camera*0,
                    math.cos(i*math.pi/6)*3,
                    math.sin(i*math.pi/6)*3,
                    25
                ])

    # Fuel pickup
    for f in fuels:
        if f["taken"]:
            continue

        fx = f["x"]
        fy = ground(fx) - 90

        if (x-fx)**2 + (y-fy)**2 < 55**2:
            f["taken"] = True
            fuel = min(100, fuel+35)

    if fuel <= 0 or y > H+150:
        game_over = True

# ---------------- CAR GRAPHICS ----------------
def draw_car():
    # Shadow
    pygame.draw.ellipse(
        screen, (30, 70, 35),
        (230, y-camera*0+28, 105, 13)
    )

    # Wheels
    for wx in [-34, 34]:
        px, py = rotate_point(wx, 18)
        sx = world_to_screen(px)

        pygame.draw.circle(
            screen, BLACK,
            (sx, int(py)), 18
        )

        pygame.draw.circle(
            screen, (150, 155, 160),
            (sx, int(py)), 9
        )

        # Wheel spokes
        for i in range(4):
            a = wheel_spin + i*math.pi/2

            ex = sx + math.cos(a)*8
            ey = py + math.sin(a)*8

            pygame.draw.line(
                screen, WHITE,
                (sx, int(py)),
                (int(ex), int(ey)), 2
            )

    # Car body polygon
    body = [
        (-55, -7),
        (-46, -25),
        (-22, -27),
        (-8, -48),
        (27, -48),
        (45, -25),
        (55, -18),
        (52, 0),
        (-53, 0)
    ]

    body_points = []

    for px, py in body:
        rx, ry = rotate_point(px, py)
        body_points.append(
            (world_to_screen(rx), int(ry))
        )

    pygame.draw.polygon(
        screen, (220, 45, 38), body_points
    )

    pygame.draw.lines(
        screen, (255, 125, 80),
        True, body_points, 3
    )

    # Window
    window = [
        (-16, -29),
        (-5, -44),
        (24, -44),
        (37, -27)
    ]

    window_points = []

    for px, py in window:
        rx, ry = rotate_point(px, py)
        window_points.append(
            (world_to_screen(rx), int(ry))
        )

    pygame.draw.polygon(
        screen, (100, 215, 255), window_points
    )

    # Headlight
    hx, hy = rotate_point(51, -14)
    pygame.draw.circle(
        screen, (255, 245, 120),
        (world_to_screen(hx), int(hy)), 5
    )

# ---------------- PARTICLES ----------------
def draw_particles():
    for p in particles[:]:
        sx = p[0] - camera

        pygame.draw.circle(
            screen, GOLD,
            (int(sx), int(p[1])),
            max(2, p[4]//7)
        )

        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 1

        if p[4] <= 0:
            particles.remove(p)

# ---------------- HUD ----------------
def draw_hud():
    # Main panel
    pygame.draw.rect(
        screen, (18, 35, 55),
        (15, 15, 260, 120),
        border_radius=18
    )

    pygame.draw.rect(
        screen, (80, 115, 140),
        (15, 15, 260, 120),
        2, border_radius=18
    )

    text("HILL CLIMB PRO", 30, 24, GOLD, 22)
    text(f"COINS: {score}", 30, 57, WHITE, 23)
    text(f"DISTANCE: {int(x/10)} m", 30, 94, WHITE, 19)

    # Fuel panel
    pygame.draw.rect(
        screen, (18, 35, 55),
        (800, 20, 270, 65),
        border_radius=15
    )

    text("FUEL", 815, 27, WHITE, 18)

    pygame.draw.rect(
        screen, (65, 65, 65),
        (880, 32, 165, 18),
        border_radius=8
    )

    color = GREEN if fuel > 30 else (240, 50, 45)

    pygame.draw.rect(
        screen, color,
        (880, 32, int(165*fuel/100), 18),
        border_radius=8
    )

    text(f"{int(abs(vx)*15)} KM/H", 815, 55, GOLD, 18)

# ---------------- GAME OVER ----------------
def draw_game_over():
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    screen.blit(overlay, (0, 0))

    title = bigfont.render(
        "GAME OVER", True, GOLD
    )

    screen.blit(
        title,
        title.get_rect(center=(W//2, 230))
    )

    text(
        f"DISTANCE: {int(x/10)} m",
        W//2-105, 300, WHITE, 25
    )

    text(
        f"TOTAL COINS: {score}",
        W//2-105, 340, GOLD, 25
    )

    text(
        "PRESS R TO RESTART",
        W//2-145, 410, GREEN, 23
    )

# ---------------- MAIN LOOP ----------------
running = True

while running:
    clock.tick(60)

    gas = False
    brake = False

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                reset()

            if event.key == pygame.K_ESCAPE:
                running = False

    keys = pygame.key.get_pressed()

    gas = keys[pygame.K_RIGHT] or keys[pygame.K_d]
    brake = keys[pygame.K_LEFT] or keys[pygame.K_a]

    physics(gas, brake)

    draw_background()
    draw_ground()
    draw_coins()
    draw_fuels()
    draw_particles()
    draw_car()
    draw_hud()

    if game_over:
        draw_game_over()

    pygame.display.flip()

pygame.quit()
sys.exit()
