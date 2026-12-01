
import pygame
import random
import math
import sys

pygame.init()

# Window
WIDTH, HEIGHT = 900, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NEON GALAXY - Space Shooter")

clock = pygame.time.Clock()

# Colors
BLACK = (5, 7, 22)
WHITE = (240, 245, 255)
CYAN = (0, 230, 255)
PURPLE = (160, 70, 255)
PINK = (255, 50, 130)
RED = (255, 65, 75)
YELLOW = (255, 220, 70)
BLUE = (40, 100, 255)

# Fonts
big_font = pygame.font.SysFont("arial", 48, bold=True)
font = pygame.font.SysFont("arial", 25, bold=True)
small_font = pygame.font.SysFont("arial", 17)

# Background stars
stars = [
    [random.randint(0, WIDTH), random.randint(0, HEIGHT),
     random.randint(1, 3)]
    for _ in range(100)
]

# Player
player = pygame.Rect(425, 540, 50, 55)
player_speed = 6
health = 100

# Game data
bullets = []
enemies = []
particles = []
score = 0
level = 1
paused = False
game_over = False
enemy_timer = 0

# Draw glowing text
def draw_text(text, font_obj, color, x, y):
    image = font_obj.render(text, True, color)
    screen.blit(image, (x, y))

# Background
def draw_background():
    screen.fill(BLACK)

    # Nebula-style glowing circles
    pygame.draw.circle(screen, (15, 12, 50), (150, 200), 180)
    pygame.draw.circle(screen, (18, 10, 45), (750, 400), 200)

    for star in stars:
        star[1] += star[2] * 0.4

        if star[1] > HEIGHT:
            star[1] = 0
            star[0] = random.randint(0, WIDTH)

        pygame.draw.circle(
            screen, (120, 150, 220),
            (star[0], int(star[1])), star[2]
        )

# Glow effect
def glow_circle(x, y, radius, color):
    for i in range(4, 0, -1):
        alpha_radius = radius + i * 5
        pygame.draw.circle(
            screen, color, (int(x), int(y)),
            alpha_radius, 1
        )

# Player spaceship
def draw_player():
    x = player.centerx
    y = player.centery

    # Engine flame
    pygame.draw.polygon(
        screen, PURPLE,
        [(x-10, y+20), (x, y+45), (x+10, y+20)]
    )

    # Ship body
    pygame.draw.polygon(
        screen, CYAN,
        [(x, y-30), (x-25, y+25),
         (x, y+15), (x+25, y+25)]
    )

    pygame.draw.polygon(
        screen, WHITE,
        [(x, y-20), (x-7, y+10), (x+7, y+10)]
    )

    glow_circle(x, y, 25, CYAN)

# Enemy spaceship
def draw_enemy(enemy):
    x, y = enemy.center

    pygame.draw.polygon(
        screen, RED,
        [(x, y+25), (x-22, y-15),
         (x, y-5), (x+22, y-15)]
    )

    pygame.draw.circle(screen, PINK, (x, y), 5)
    glow_circle(x, y, 20, RED)

# Bullets
def draw_bullets():
    for bullet in bullets:
        pygame.draw.rect(screen, CYAN, bullet, border_radius=5)
        pygame.draw.circle(
            screen, WHITE,
            bullet.center, 5
        )

# Health bar
def draw_health():
    pygame.draw.rect(
        screen, (40, 45, 70),
        (25, 75, 200, 18), border_radius=10
    )

    pygame.draw.rect(
        screen, CYAN,
        (25, 75, max(0, health * 2), 18),
        border_radius=10
    )

    draw_text("HEALTH", small_font, WHITE, 25, 48)

# Dashboard
def draw_dashboard():
    pygame.draw.rect(
        screen, (18, 22, 50),
        (0, 0, WIDTH, 115)
    )

    pygame.draw.line(
        screen, CYAN, (0, 115), (WIDTH, 115), 2
    )

    draw_text(
        "NEON GALAXY", font, CYAN, 25, 12
    )

    draw_text(
        f"SCORE  {score}", font, WHITE, 350, 35
    )

    draw_text(
        f"LEVEL  {level}", font, PURPLE, 680, 35
    )

    draw_health()

# Particles
def create_explosion(x, y):
    for _ in range(12):
        particles.append([
            x, y,
            random.uniform(-4, 4),
            random.uniform(-4, 4),
            random.randint(15, 30)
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

# Main game loop
running = True

while running:

    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_SPACE:
                if not game_over and not paused:
                    bullets.append(
                        pygame.Rect(
                            player.centerx - 4,
                            player.top, 8, 20
                        )
                    )

            if event.key == pygame.K_p and not game_over:
                paused = not paused

            if event.key == pygame.K_r and game_over:
                player.x = 425
                health = 100
                score = 0
                level = 1
                bullets.clear()
                enemies.clear()
                particles.clear()
                game_over = False
                paused = False

    draw_background()

    if not paused and not game_over:

        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] and player.left > 0:
            player.x -= player_speed

        if keys[pygame.K_RIGHT] and player.right < WIDTH:
            player.x += player_speed

        if keys[pygame.K_UP] and player.top > 115:
            player.y -= player_speed

        if keys[pygame.K_DOWN] and player.bottom < HEIGHT:
            player.y += player_speed

        # Bullets movement
        for bullet in bullets[:]:
            bullet.y -= 10

            if bullet.bottom < 115:
                bullets.remove(bullet)

        # Spawn enemies
        enemy_timer += 1

        if enemy_timer > max(15, 55 - level * 3):
            enemies.append(
                pygame.Rect(
                    random.randint(30, WIDTH-60),
                    120, 40, 40
                )
            )
            enemy_timer = 0

        # Enemy movement
        for enemy in enemies[:]:
            enemy.y += 2 + level

            if enemy.top > HEIGHT:
                enemies.remove(enemy)
                health -= 10

            elif player.colliderect(enemy):
                enemies.remove(enemy)
                create_explosion(enemy.centerx, enemy.centery)
                health -= 20

        # Bullet collision
        for bullet in bullets[:]:
            for enemy in enemies[:]:
                if bullet.colliderect(enemy):
                    if bullet in bullets:
                        bullets.remove(bullet)

                    if enemy in enemies:
                        enemies.remove(enemy)

                    score += 10
                    create_explosion(
                        enemy.centerx, enemy.centery
                    )
                    break

        # Level system
        level = 1 + score // 100

        if health <= 0:
            health = 0
            game_over = True

    # Draw objects
    draw_dashboard()
    draw_player()
    draw_bullets()

    for enemy in enemies:
        draw_enemy(enemy)

    update_particles()

    # Pause screen
    if paused:
        pygame.draw.rect(
            screen, (15, 20, 45),
            (250, 260, 400, 130),
            border_radius=20
        )

        draw_text(
            "PAUSED", big_font, CYAN, 345, 280
        )

        draw_text(
            "Press P to Resume",
            small_font, WHITE, 365, 345
        )

    # Game over screen
    if game_over:
        pygame.draw.rect(
            screen, (15, 18, 42),
            (190, 220, 520, 230),
            border_radius=25
        )

        pygame.draw.rect(
            screen, PURPLE,
            (190, 220, 520, 230), 2,
            border_radius=25
        )

        draw_text(
            "GAME OVER", big_font, PINK, 315, 245
        )

        draw_text(
            f"FINAL SCORE: {score}",
            font, WHITE, 340, 315
        )

        draw_text(
            "Press R to Play Again",
            small_font, CYAN, 350, 375
        )

    pygame.display.flip()

pygame.quit()
sys.exit()
