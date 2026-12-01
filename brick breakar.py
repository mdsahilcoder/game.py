"""
 BRICK BREAKER  -  10 LEVELS  -  pygame

Install:  pip install pygame
Run:      python brick_breaker.py

Controls:
  Mouse / Left-Right (A-D)  -> paddle move
  SPACE / Click             -> ball launch / next level
  P ya ESC                  -> pause
  F ya F11                  -> fullscreen on/off
  R                         -> restart (game over ke baad)
"""
import math
import os
import random
import sys

import pygame

pygame.init()

# ------------------------------------------------------------------ setup
W, H = 900, 650
HUD_H = 56
FPS = 60

# SCALED + FULLSCREEN: game poori screen par aati hai, aspect ratio same rehta hai
# aur mouse position apne aap sahi map hoti hai.
try:
    screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.FULLSCREEN)
except pygame.error:
    screen = pygame.display.set_mode((W, H))


def toggle_fullscreen():
    try:
        pygame.display.toggle_fullscreen()
    except pygame.error:
        pass
pygame.display.set_caption("Neon Brick Breaker")
clock = pygame.time.Clock()
canvas = pygame.Surface((W, H))

FONT_FAMILY = "segoeui,helveticaneue,arial,dejavusans"
f_title = pygame.font.SysFont(FONT_FAMILY, 68, bold=True)
f_big = pygame.font.SysFont(FONT_FAMILY, 44, bold=True)
f_mid = pygame.font.SysFont(FONT_FAMILY, 26, bold=True)
f_small = pygame.font.SysFont(FONT_FAMILY, 18)
f_tiny = pygame.font.SysFont(FONT_FAMILY, 15, bold=True)

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.txt")

ROW_COLORS = [
    (255, 85, 125),
    (255, 145, 65),
    (255, 212, 75),
    (95, 232, 135),
    (75, 205, 255),
    (155, 125, 255),
]

# ------------------------------------------------------------------ levels
# '.' = khali jagah
# 'a'-'f' = normal brick (1 hit), alag-alag colors
# 'A'-'F' = strong brick (2 hits)
LEVELS = [
    # 1 - simple shuruaat
    ["aaaaaaaaaaaa",
     "bbbbbbbbbbbb",
     "cccccccccccc",
     "dddddddddddd"],
    # 2 - checkerboard
    ["a.a.a.a.a.a.",
     ".b.b.b.b.b.b",
     "c.c.c.c.c.c.",
     ".d.d.d.d.d.d",
     "e.e.e.e.e.e."],
    # 3 - pyramid
    [".....aa.....",
     "....bbbb....",
     "...cccccc...",
     "..dddddddd..",
     ".eeeeeeeeee.",
     "ffffffffffff"],
    # 4 - upar strong bricks
    ["AAAAAAAAAAAA",
     "bbbbbbbbbbbb",
     "cccccccccccc",
     "dddddddddddd",
     "eeeeeeeeeeee"],
    # 5 - strong pillars
    ["AA.bb..bb.AA",
     "AA.cc..cc.AA",
     "AA.dd..dd.AA",
     "AA.ee..ee.AA",
     "AA.ff..ff.AA",
     "AA.aa..aa.AA"],
    # 6 - diamond
    [".....aa.....",
     "....bbbb....",
     "...cccccc...",
     "..DDDDDDDD..",
     ".eeeeeeeeee.",
     "..ffffffff..",
     "...AAAAAA...",
     "....bbbb....",
     ".....cc....."],
    # 7 - fortress
    ["aaaaaaaaaaaa",
     "b..........b",
     "c.DDDDDDDD.c",
     "d.D......D.d",
     "e.DDDDDDDD.e",
     "f..........f",
     "aaaaaaaaaaaa"],
    # 8 - diagonal lehrein
    ["AA..AA..AA..",
     "B..BB..BB..B",
     "..cc..cc..cc",
     ".dd..dd..dd.",
     "ee..ee..ee..",
     "f..ff..ff..f",
     "..aa..aa..aa",
     ".bb..bb..bb."],
    # 9 - heavy wall
    ["AAAAAAAAAAAA",
     "BBBBBBBBBBBB",
     "CCC.CCCC.CCC",
     "DDD.DDDD.DDD",
     "eeeeeeeeeeee",
     "ffffffffffff",
     "aaaaaaaaaaaa"],
    # 10 - final boss: rainbow heart
    ["..BBB..BBB..",
     ".BBBBBBBBBB.",
     "BBBBBBBBBBBB",
     "BBBBBBBBBBBB",
     ".CCCCCCCCCC.",
     "..DDDDDDDD..",
     "...EEEEEE...",
     "....FFFF....",
     ".....AA....."],
]
MAX_LEVEL = len(LEVELS)

# ------------------------------------------------------------------ helpers
def lighter(c, amt=60):
    return tuple(min(255, v + amt) for v in c)


def darker(c, f=0.55):
    return tuple(int(v * f) for v in c)


def load_high():
    try:
        with open(SAVE_FILE) as f:
            return int(f.read().strip())
    except Exception:
        return 0


def save_high(v):
    try:
        with open(SAVE_FILE, "w") as f:
            f.write(str(v))
    except Exception:
        pass


_glow_cache = {}


def glow(surf, color, pos, radius, strength=90):
    key = (color, radius, strength)
    if key not in _glow_cache:
        g = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        steps = 14
        for i in range(steps, 0, -1):
            r = int(radius * i / steps)
            a = int(strength * (1 - i / steps) ** 2 + 2)
            pygame.draw.circle(g, (*color, min(255, a)), (radius, radius), r)
        _glow_cache[key] = g
    g = _glow_cache[key]
    surf.blit(g, (pos[0] - radius, pos[1] - radius))


def text(surf, s, font, color, center=None, topleft=None, topright=None, shadow=True):
    img = font.render(s, True, color)
    rect = img.get_rect()
    if center:
        rect.center = center
    elif topleft:
        rect.topleft = topleft
    elif topright:
        rect.topright = topright
    if shadow:
        sh = font.render(s, True, (0, 0, 0))
        surf.blit(sh, (rect.x + 2, rect.y + 3))
    surf.blit(img, rect)
    return rect


def make_background():
    bg = pygame.Surface((W, H))
    top, bot = (10, 8, 32), (40, 12, 62)
    for y in range(H):
        t = y / H
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        pygame.draw.line(bg, c, (0, y), (W, y))
    return bg


BG = make_background()
STARS = [
    [random.uniform(0, W), random.uniform(0, H), random.uniform(0.1, 0.6),
     random.choice([1, 1, 2]), random.randint(80, 200)]
    for _ in range(90)
]


def draw_heart(surf, cx, cy, size, color):
    r = size // 2
    pygame.draw.circle(surf, color, (cx - r // 1.2, cy - r // 3), r)
    pygame.draw.circle(surf, color, (cx + r // 1.2, cy - r // 3), r)
    pygame.draw.polygon(surf, color, [
        (cx - size + 1, cy - 1), (cx + size - 1, cy - 1), (cx, cy + size)])


# ------------------------------------------------------------------ objects
class Brick:
    def __init__(self, x, y, w, h, color, hp):
        self.rect = pygame.Rect(x, y, w, h)
        self.color = color
        self.hp = hp
        self.flash = 0

    def draw(self, surf):
        c = self.color if self.hp == 1 else darker(self.color, 0.8)
        if self.flash > 0:
            c = lighter(c, 80)
            self.flash -= 1
        pygame.draw.rect(surf, darker(c, 0.5), self.rect.move(0, 3), border_radius=7)
        pygame.draw.rect(surf, c, self.rect, border_radius=7)
        hi = pygame.Rect(self.rect.x + 4, self.rect.y + 3, self.rect.w - 8, self.rect.h // 3)
        pygame.draw.rect(surf, lighter(c, 55), hi, border_radius=5)
        if self.hp > 1:
            pygame.draw.rect(surf, (255, 255, 255), self.rect, 2, border_radius=7)


class Particle:
    def __init__(self, x, y, color):
        a = random.uniform(0, math.tau)
        s = random.uniform(1.5, 6)
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(a) * s, math.sin(a) * s - 1.5
        self.life = self.max = random.randint(25, 45)
        self.color = color
        self.size = random.uniform(2, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.18
        self.vx *= 0.98
        self.life -= 1

    def draw(self, surf):
        t = self.life / self.max
        c = tuple(int(v * t) for v in self.color)
        pygame.draw.circle(surf, c, (int(self.x), int(self.y)), max(1, int(self.size * t)))


class PowerUp:
    TYPES = {
        "W": ((90, 230, 130), "Wide"),
        "S": ((75, 205, 255), "Slow"),
        "L": ((255, 85, 125), "Life"),
    }

    def __init__(self, x, y, kind):
        self.kind = kind
        self.color = self.TYPES[kind][0]
        self.rect = pygame.Rect(0, 0, 42, 22)
        self.rect.center = (x, y)
        self.t = 0

    def update(self):
        self.rect.y += 3
        self.t += 1

    def draw(self, surf):
        glow(surf, self.color, self.rect.center, 40, 70)
        pygame.draw.rect(surf, darker(self.color, 0.5), self.rect.move(0, 2), border_radius=11)
        pygame.draw.rect(surf, self.color, self.rect, border_radius=11)
        text(surf, self.kind, f_tiny, (20, 20, 30), center=self.rect.center, shadow=False)


# ------------------------------------------------------------------ game
class Game:
    def __init__(self):
        self.high = load_high()
        self.state = "menu"   # menu, playing, paused, levelclear, gameover
        self.t = 0
        self.shake = 0
        self.reset()

    # ---- setup
    def reset(self):
        self.score = 0
        self.lives = 3
        self.level = 1
        self.combo = 0
        self.particles = []
        self.powerups = []
        self.popups = []
        self.new_level()

    def new_level(self):
        self.paddle_w = 120
        self.paddle_target = 120
        self.paddle_x = W / 2
        self.wide_t = 0
        self.slow_t = 0
        self.build_bricks()
        self.reset_ball()

    def build_bricks(self):
        self.bricks = []
        layout = LEVELS[self.level - 1]
        cols = 12
        gap = 6
        bw = (W - 60 - gap * (cols - 1)) // cols
        bh = 24
        for r, row in enumerate(layout):
            for c, ch in enumerate(row):
                if ch == ".":
                    continue
                idx = ord(ch.lower()) - ord("a")
                hp = 2 if ch.isupper() else 1
                x = 30 + c * (bw + gap)
                y = HUD_H + 40 + r * (bh + gap)
                self.bricks.append(Brick(x, y, bw, bh, ROW_COLORS[idx % len(ROW_COLORS)], hp))

    def reset_ball(self):
        self.stuck = True
        self.bx = self.paddle_x
        self.by = H - 70
        self.vx = self.vy = 0
        self.trail = []
        self.combo = 0

    def base_speed(self):
        s = 6.0 + 0.5 * (self.level - 1)
        if self.slow_t > 0:
            s *= 0.7
        return min(s, 11)

    # ---- actions
    def launch(self):
        a = math.radians(random.uniform(-25, 25))
        sp = self.base_speed()
        self.vx, self.vy = math.sin(a) * sp, -math.cos(a) * sp
        self.stuck = False

    def add_popup(self, s, x, y, color=(255, 255, 255)):
        self.popups.append([s, x, y, 45, color])

    def burst(self, x, y, color, n=14):
        for _ in range(n):
            self.particles.append(Particle(x, y, color))

    def apply_power(self, kind):
        if kind == "W":
            self.wide_t = 600
            self.add_popup("WIDE PADDLE", self.paddle_x, H - 100, (90, 230, 130))
        elif kind == "S":
            self.slow_t = 480
            self.add_popup("SLOW BALL", self.paddle_x, H - 100, (75, 205, 255))
        elif kind == "L":
            self.lives = min(5, self.lives + 1)
            self.add_popup("+1 LIFE", self.paddle_x, H - 100, (255, 85, 125))

    def lose_life(self):
        self.lives -= 1
        self.shake = 18
        if self.lives <= 0:
            self.state = "gameover"
            if self.score > self.high:
                self.high = self.score
                save_high(self.high)
        else:
            self.wide_t = self.slow_t = 0
            self.paddle_target = 120
            self.reset_ball()

    # ---- update
    def update(self):
        self.t += 1
        for s in STARS:
            s[1] += s[2]
            if s[1] > H:
                s[0], s[1] = random.uniform(0, W), 0

        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]
        for pp in self.popups:
            pp[2] -= 0.8
            pp[3] -= 1
        self.popups = [pp for pp in self.popups if pp[3] > 0]
        if self.shake > 0:
            self.shake -= 1

        if self.state != "playing":
            return

        # paddle
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.paddle_x -= 11
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.paddle_x += 11

        if self.wide_t > 0:
            self.wide_t -= 1
            self.paddle_target = 190
        else:
            self.paddle_target = 120
        if self.slow_t > 0:
            self.slow_t -= 1
        self.paddle_w += (self.paddle_target - self.paddle_w) * 0.15
        half = self.paddle_w / 2
        self.paddle_x = max(half + 8, min(W - half - 8, self.paddle_x))
        paddle = self.paddle_rect()

        r = 9
        if self.stuck:
            self.bx = self.paddle_x
            self.by = paddle.top - r - 1
        else:
            self.bx += self.vx
            self.by += self.vy

            # keep speed constant
            sp = self.base_speed()
            mag = math.hypot(self.vx, self.vy) or 1
            self.vx, self.vy = self.vx / mag * sp, self.vy / mag * sp
            if abs(self.vy) < 2:
                self.vy = 2 if self.vy >= 0 else -2

            # walls
            if self.bx < r:
                self.bx, self.vx = r, abs(self.vx)
            elif self.bx > W - r:
                self.bx, self.vx = W - r, -abs(self.vx)
            if self.by < HUD_H + r:
                self.by, self.vy = HUD_H + r, abs(self.vy)

            # paddle
            ball_rect = pygame.Rect(self.bx - r, self.by - r, r * 2, r * 2)
            if self.vy > 0 and ball_rect.colliderect(paddle):
                off = (self.bx - self.paddle_x) / half
                off = max(-1, min(1, off))
                ang = off * math.radians(62)
                self.vx, self.vy = math.sin(ang) * sp, -math.cos(ang) * sp
                self.by = paddle.top - r - 1
                self.combo = 0
                self.burst(self.bx, paddle.top, (120, 220, 255), 5)

            # bricks
            ball_rect = pygame.Rect(self.bx - r, self.by - r, r * 2, r * 2)
            for b in self.bricks:
                if ball_rect.colliderect(b.rect):
                    ox = min(ball_rect.right - b.rect.left, b.rect.right - ball_rect.left)
                    oy = min(ball_rect.bottom - b.rect.top, b.rect.bottom - ball_rect.top)
                    if ox < oy:
                        self.vx = -self.vx
                    else:
                        self.vy = -self.vy
                    b.hp -= 1
                    b.flash = 5
                    if b.hp <= 0:
                        self.bricks.remove(b)
                        self.combo += 1
                        pts = 10 + 5 * self.combo
                        self.score += pts
                        self.burst(b.rect.centerx, b.rect.centery, b.color)
                        self.add_popup(f"+{pts}", b.rect.centerx, b.rect.centery, b.color)
                        if random.random() < 0.16:
                            self.powerups.append(PowerUp(b.rect.centerx, b.rect.centery,
                                                         random.choice("WWSSL")))
                    else:
                        self.score += 5
                        self.burst(b.rect.centerx, b.rect.centery, (255, 255, 255), 4)
                    self.shake = max(self.shake, 4)
                    break

            # trail
            self.trail.append((self.bx, self.by))
            if len(self.trail) > 14:
                self.trail.pop(0)

            # fell down
            if self.by > H + 30:
                self.lose_life()

        # power-ups
        for pu in self.powerups:
            pu.update()
            if pu.rect.colliderect(paddle):
                self.apply_power(pu.kind)
                self.burst(pu.rect.centerx, pu.rect.centery, pu.color, 12)
                pu.rect.y = H + 100
        self.powerups = [p for p in self.powerups if p.rect.y < H + 50]

        if self.score > self.high:
            self.high = self.score

        if not self.bricks and self.state == "playing":
            self.score += 50 * self.lives          # bachi hui lives ka bonus
            if self.score > self.high:
                self.high = self.score
            save_high(self.high)
            self.shake = 10
            self.state = "win" if self.level >= MAX_LEVEL else "levelclear"

    def paddle_rect(self):
        rect = pygame.Rect(0, 0, int(self.paddle_w), 16)
        rect.centerx = int(self.paddle_x)
        rect.y = H - 48
        return rect

    # ---- draw
    def draw(self):
        c = canvas
        c.blit(BG, (0, 0))
        for x, y, sp, sz, br in STARS:
            tw = br + int(40 * math.sin(self.t * 0.05 + x))
            col = (min(255, tw),) * 3
            pygame.draw.circle(c, col, (int(x), int(y)), sz)

        if self.state == "menu":
            self.draw_menu(c)
        else:
            self.draw_world(c)
            self.draw_hud(c)
            if self.state == "paused":
                self.draw_overlay(c, "PAUSED", "P dabao ya SPACE se resume karo")
            elif self.state == "levelclear":
                self.draw_overlay(c, f"LEVEL {self.level} CLEAR!",
                                  "SPACE dabao agle level ke liye", (95, 232, 135))
            elif self.state == "win":
                self.draw_overlay(c, "YOU WIN!",
                                  f"Saare {MAX_LEVEL} levels complete!   Score: {self.score}   (SPACE = menu)",
                                  (255, 212, 75))
            elif self.state == "gameover":
                self.draw_overlay(c, "GAME OVER",
                                  f"Score: {self.score}     Best: {self.high}     (R = restart)",
                                  (255, 85, 125))

        ox = oy = 0
        if self.shake > 0:
            ox = random.randint(-self.shake, self.shake) // 2
            oy = random.randint(-self.shake, self.shake) // 2
        screen.fill((0, 0, 0))
        screen.blit(c, (ox, oy))
        pygame.display.flip()

    def draw_world(self, c):
        for b in self.bricks:
            b.draw(c)
        for pu in self.powerups:
            pu.draw(c)
        for p in self.particles:
            p.draw(c)

        # paddle
        pr = self.paddle_rect()
        glow(c, (80, 190, 255), pr.center, int(pr.w * 0.8), 70)
        pygame.draw.rect(c, (30, 90, 150), pr.move(0, 3), border_radius=9)
        pygame.draw.rect(c, (90, 200, 255), pr, border_radius=9)
        pygame.draw.rect(c, (190, 240, 255), (pr.x + 6, pr.y + 2, pr.w - 12, 5), border_radius=3)

        # ball
        for i, (tx, ty) in enumerate(self.trail):
            t = (i + 1) / max(1, len(self.trail))
            col = (int(255 * t), int(220 * t), int(120 * t))
            pygame.draw.circle(c, col, (int(tx), int(ty)), max(1, int(9 * t * 0.8)))
        glow(c, (255, 220, 120), (int(self.bx), int(self.by)), 38, 110)
        pygame.draw.circle(c, (255, 255, 255), (int(self.bx), int(self.by)), 9)
        pygame.draw.circle(c, (255, 225, 140), (int(self.bx), int(self.by)), 9, 2)

        if self.stuck and self.state == "playing":
            pulse = 200 + int(55 * math.sin(self.t * 0.1))
            text(c, "SPACE ya CLICK se ball chhodo", f_small, (pulse, pulse, pulse),
                 center=(W // 2, H // 2 + 90))

        for s, x, y, life, col in self.popups:
            col2 = tuple(int(v * min(1, life / 20)) for v in col)
            text(c, s, f_tiny, col2, center=(int(x), int(y)), shadow=False)

    def draw_hud(self, c):
        panel = pygame.Surface((W, HUD_H), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 120))
        c.blit(panel, (0, 0))
        pygame.draw.line(c, (120, 90, 220), (0, HUD_H), (W, HUD_H), 2)

        text(c, f"SCORE  {self.score}", f_mid, (255, 255, 255), topleft=(20, 12))
        text(c, f"BEST {self.high}", f_tiny, (255, 212, 75), topleft=(22, 40), shadow=False)
        text(c, f"LEVEL {self.level} / {MAX_LEVEL}", f_mid, (160, 140, 255), center=(W // 2, HUD_H // 2))

        for i in range(self.lives):
            draw_heart(c, W - 30 - i * 34, 22, 11, (255, 85, 125))

        if self.combo >= 2:
            text(c, f"COMBO x{self.combo}", f_tiny, (255, 212, 75),
                 center=(W // 2, HUD_H + 16))

        # power-up timers
        y = H - 20
        if self.wide_t > 0:
            self.draw_timer(c, 20, y, self.wide_t / 600, (90, 230, 130), "WIDE")
        if self.slow_t > 0:
            self.draw_timer(c, 150, y, self.slow_t / 480, (75, 205, 255), "SLOW")

    def draw_timer(self, c, x, y, frac, color, label):
        text(c, label, f_tiny, color, topleft=(x, y - 16), shadow=False)
        pygame.draw.rect(c, (40, 40, 60), (x + 44, y - 12, 70, 8), border_radius=4)
        pygame.draw.rect(c, color, (x + 44, y - 12, int(70 * frac), 8), border_radius=4)

    def draw_overlay(self, c, title, sub, color=(160, 140, 255)):
        ov = pygame.Surface((W, H), pygame.SRCALPHA)
        ov.fill((5, 3, 20, 190))
        c.blit(ov, (0, 0))
        box = pygame.Rect(0, 0, 640, 220)
        box.center = (W // 2, H // 2)
        pygame.draw.rect(c, (22, 18, 55), box, border_radius=22)
        pygame.draw.rect(c, color, box, 3, border_radius=22)
        glow(c, color, (W // 2, H // 2 - 40), 160, 60)
        text(c, title, f_big, color, center=(W // 2, H // 2 - 35))
        text(c, sub, f_small, (225, 225, 240), center=(W // 2, H // 2 + 35))

    def draw_menu(self, c):
        cx = W // 2
        pulse = math.sin(self.t * 0.05)
        glow(c, (150, 100, 255), (cx, 190), 260, 70)
        text(c, "NEON", f_title, (255, 120, 170), center=(cx, 140 + int(pulse * 4)))
        text(c, "BRICK BREAKER", f_title, (120, 220, 255), center=(cx, 215 + int(pulse * 4)))

        # decorative bricks
        for i in range(10):
            col = ROW_COLORS[i % len(ROW_COLORS)]
            r = pygame.Rect(cx - 5 * 62 + i * 62, 290, 56, 20)
            pygame.draw.rect(c, darker(col, 0.5), r.move(0, 3), border_radius=6)
            pygame.draw.rect(c, col, r, border_radius=6)
            pygame.draw.rect(c, lighter(col, 55), (r.x + 4, r.y + 3, r.w - 8, 6), border_radius=4)

        a = 200 + int(55 * math.sin(self.t * 0.1))
        text(c, "SPACE ya CLICK dabake start karo", f_mid, (a, a, a), center=(cx, 380))

        lines = [
            "Mouse ya  <- ->  / A D  se paddle chalao",
            "P / ESC  =  pause      R  =  restart      F / F11  =  fullscreen",
            f"{MAX_LEVEL} levels hain - sabko clear karke jeeto!",
            "Power-ups pakdo:  W = bada paddle   S = slow ball   L = extra life",
        ]
        for i, s in enumerate(lines):
            text(c, s, f_small, (190, 190, 215), center=(cx, 450 + i * 30))
        text(c, f"HIGH SCORE:  {self.high}", f_mid, (255, 212, 75), center=(cx, 600))


# ------------------------------------------------------------------ main
def main():
    g = Game()
    pygame.mouse.set_visible(True)

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                save_high(g.high)
                pygame.quit()
                sys.exit()

            if e.type == pygame.MOUSEMOTION and g.state == "playing":
                g.paddle_x = e.pos[0]

            action = (e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE) or \
                     (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1)
            if action:
                if g.state == "menu":
                    g.reset()
                    g.state = "playing"
                elif g.state == "playing" and g.stuck:
                    g.launch()
                elif g.state == "paused":
                    g.state = "playing"
                elif g.state == "levelclear":
                    g.level += 1
                    g.new_level()
                    g.state = "playing"
                elif g.state in ("gameover", "win"):
                    g.state = "menu"

            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_F11, pygame.K_f):
                    toggle_fullscreen()
                if e.key in (pygame.K_p, pygame.K_ESCAPE):
                    if g.state == "playing":
                        g.state = "paused"
                    elif g.state == "paused":
                        g.state = "playing"
                if e.key == pygame.K_r and g.state in ("gameover", "paused", "playing"):
                    g.reset()
                    g.state = "playing"

        g.update()
        g.draw()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
