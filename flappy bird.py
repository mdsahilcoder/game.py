"""
FLAPPY BIRD  -  pygame  (poora graphics code se bana hai, koi image file nahi chahiye)

Install:  pip install pygame
Run:      python flappy_bird.py

Controls:
  SPACE / UP / W / Mouse Click  -> udo (flap)
  P ya ESC                      -> pause
  F ya F11                      -> fullscreen on/off
  Q                             -> band karo (menu / pause / game over mein)
"""
import math
import os
import random
import sys

import pygame

pygame.init()

# ------------------------------------------------------------------ setup
W, H = 900, 650
GROUND_Y = H - 100
FPS = 60

# SCALED + FULLSCREEN: game poori screen par aati hai, aspect ratio same rehta hai
try:
    screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.FULLSCREEN)
except pygame.error:
    screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()
canvas = pygame.Surface((W, H))
NIGHT = pygame.Surface((W, H), pygame.SRCALPHA)


def toggle_fullscreen():
    try:
        pygame.display.toggle_fullscreen()
    except pygame.error:
        pass


FONT_FAMILY = "segoeui,helveticaneue,arial,dejavusans"
f_title = pygame.font.SysFont(FONT_FAMILY, 104, bold=True)
f_score = pygame.font.SysFont(FONT_FAMILY, 88, bold=True)
f_big = pygame.font.SysFont(FONT_FAMILY, 54, bold=True)
f_mid = pygame.font.SysFont(FONT_FAMILY, 30, bold=True)
f_small = pygame.font.SysFont(FONT_FAMILY, 20, bold=True)
f_tiny = pygame.font.SysFont(FONT_FAMILY, 16, bold=True)

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flappy_highscore.txt")

# ------------------------------------------------------------------ helpers
def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(a, b, t):
    t = clamp(t)
    return (int(a[0] + (b[0] - a[0]) * t),
            int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))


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
    strength = int(strength // 8 * 8)
    if strength <= 0:
        return
    key = (color, radius, strength)
    if key not in _glow_cache:
        g = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        steps = 16
        for i in range(steps, 0, -1):
            r = int(radius * i / steps)
            a = int(strength * (1 - i / steps) ** 2 + 2)
            pygame.draw.circle(g, (*color, min(255, a)), (radius, radius), r)
        _glow_cache[key] = g
    surf.blit(_glow_cache[key], (pos[0] - radius, pos[1] - radius))


_text_cache = {}


def outlined_surface(s, font, color=(255, 255, 255), outline=(60, 40, 70), width=3, shadow=True):
    key = (s, id(font), color, outline, width, shadow)
    if key in _text_cache:
        return _text_cache[key]
    if len(_text_cache) > 300:
        _text_cache.clear()
    base = font.render(s, True, color)
    edge = font.render(s, True, outline)
    w, h = base.get_size()
    surf = pygame.Surface((w + width * 2, h + width * 2 + 5), pygame.SRCALPHA)
    if shadow:
        sh = font.render(s, True, (0, 0, 0))
        sh.set_alpha(90)
        for dx in range(-width, width + 1):
            for dy in range(-width, width + 1):
                if dx * dx + dy * dy <= width * width + 1:
                    surf.blit(sh, (width + dx, width + dy + 5))
    for dx in range(-width, width + 1):
        for dy in range(-width, width + 1):
            if dx * dx + dy * dy <= width * width + 1:
                surf.blit(edge, (width + dx, width + dy))
    surf.blit(base, (width, width))
    _text_cache[key] = surf
    return surf


def otext(surf, s, font, center=None, topright=None, topleft=None,
          color=(255, 255, 255), outline=(60, 40, 70), width=3, scale=1.0, alpha=255):
    img = outlined_surface(s, font, color, outline, width)
    if scale != 1.0:
        img = pygame.transform.rotozoom(img, 0, scale)
    if alpha < 255:
        img = img.copy()
        img.set_alpha(alpha)
    rect = img.get_rect()
    if center:
        rect.center = center
    elif topright:
        rect.topright = topright
    elif topleft:
        rect.topleft = topleft
    surf.blit(img, rect)
    return rect


def circle_rect(cx, cy, r, rect):
    nx = max(rect.left, min(cx, rect.right))
    ny = max(rect.top, min(cy, rect.bottom))
    return (cx - nx) ** 2 + (cy - ny) ** 2 < r * r


def star_points(cx, cy, ro, ri):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = ro if i % 2 == 0 else ri
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


# ------------------------------------------------------------------ sky
# (upar ka rang, neeche ka rang, raat ka weight)
PALETTES = [
    ((88, 190, 255), (205, 240, 255), 0.0),    # din
    ((92, 80, 170), (255, 160, 110), 0.25),    # shaam
    ((8, 10, 40), (32, 44, 100), 1.0),         # raat
    ((120, 110, 190), (255, 190, 170), 0.3),   # subah
]


def sky(p):
    i = math.floor(p)
    f = p - i
    f = f * f * (3 - 2 * f)
    a = PALETTES[i % 4]
    b = PALETTES[(i + 1) % 4]
    return lerp_color(a[0], b[0], f), lerp_color(a[1], b[1], f), lerp(a[2], b[2], f)


# ------------------------------------------------------------------ pipes
PIPE_W, CAP_W, CAP_H = 86, 104, 38


def pipe_color(t):
    f = max(0.0, 1 - abs(t - 0.32) / 0.6)
    c = lerp_color((38, 130, 36), (140, 230, 80), f)
    if 0.10 < t < 0.17:
        c = lerp_color(c, (220, 255, 170), 0.55)
    if t > 0.82:
        c = lerp_color(c, (25, 90, 28), (t - 0.82) / 0.18 * 0.7)
    return c


def make_pipe_surfaces():
    body = pygame.Surface((PIPE_W, H))
    for x in range(PIPE_W):
        pygame.draw.line(body, pipe_color(x / PIPE_W), (x, 0), (x, H))
    pygame.draw.rect(body, (24, 70, 24), (0, 0, 3, H))
    pygame.draw.rect(body, (24, 70, 24), (PIPE_W - 3, 0, 3, H))

    cap = pygame.Surface((CAP_W, CAP_H))
    for x in range(CAP_W):
        pygame.draw.line(cap, pipe_color(x / CAP_W), (x, 0), (x, CAP_H))
    cap = cap.convert_alpha()
    mask = pygame.Surface((CAP_W, CAP_H), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, CAP_W, CAP_H), border_radius=9)
    cap.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    pygame.draw.rect(cap, (24, 70, 24), (0, 0, CAP_W, CAP_H), 3, border_radius=9)
    return body, cap


PIPE_BODY, PIPE_CAP = make_pipe_surfaces()


# ------------------------------------------------------------------ bird
def make_bird(frame):
    S = 4
    sw, sh = 60, 52
    surf = pygame.Surface((sw * S, sh * S), pygame.SRCALPHA)
    dark = (70, 45, 25)

    def circ(col, cx, cy, r):
        pygame.draw.circle(surf, col, (int(cx * S), int(cy * S)), int(r * S))

    def ell(col, x, y, w, h):
        pygame.draw.ellipse(surf, col, (int(x * S), int(y * S), int(w * S), int(h * S)))

    def poly(col, pts):
        sp = [(int(x * S), int(y * S)) for x, y in pts]
        pygame.draw.polygon(surf, col, sp)
        pygame.draw.polygon(surf, dark, sp, S)

    # tail
    ell(dark, 0, 22, 16, 12)
    ell((235, 150, 40), 1.5, 23.5, 13, 9)
    # body
    circ(dark, 27, 26, 18.5)
    circ((240, 170, 30), 27, 27, 17)
    circ((255, 215, 60), 27, 25.5, 15.5)
    ell((255, 243, 160), 17, 12, 11, 6)
    ell((255, 238, 185), 19, 28, 20, 10)
    # wing
    wy = [21, 28, 34][frame]
    ell(dark, 8, wy - 6.5, 19, 13)
    ell((252, 243, 205), 9.2, wy - 5.3, 16.6, 10.6)
    ell((255, 190, 90), 9.2, wy - 1.5, 16.6, 6.8)
    # beak
    poly((235, 85, 35), [(41, 29.5), (55, 31.5), (41, 35)])
    poly((255, 125, 40), [(41, 24), (57, 26.5), (42, 29.5)])
    # cheek + eye
    circ((255, 150, 130), 34, 30, 3)
    circ(dark, 36, 19, 7.5)
    circ((255, 255, 255), 36, 19, 6.3)
    circ((20, 20, 30), 38, 19.5, 3.2)
    circ((255, 255, 255), 39, 18.3, 1.2)
    return pygame.transform.smoothscale(surf, (sw, sh))


BIRD = [make_bird(i) for i in range(3)]


def draw_medal(c, cx, cy, score):
    if score >= 40:
        col, rim = (190, 235, 255), (90, 150, 190)
    elif score >= 30:
        col, rim = (255, 205, 50), (170, 120, 20)
    elif score >= 20:
        col, rim = (205, 210, 222), (110, 115, 130)
    elif score >= 10:
        col, rim = (214, 132, 66), (130, 70, 30)
    else:
        pygame.draw.circle(c, (170, 150, 120), (cx, cy), 40)
        pygame.draw.circle(c, (205, 188, 150), (cx, cy), 34)
        otext(c, "?", f_big, center=(cx, cy - 2), color=(170, 150, 120), outline=(205, 188, 150), width=1)
        return
    pygame.draw.circle(c, (70, 50, 60), (cx, cy + 4), 42)
    pygame.draw.circle(c, rim, (cx, cy), 40)
    pygame.draw.circle(c, col, (cx, cy), 34)
    pygame.draw.circle(c, tuple(min(255, v + 45) for v in col), (cx, cy), 28, 3)
    pygame.draw.polygon(c, rim, star_points(cx, cy + 1, 20, 8))
    pygame.draw.polygon(c, tuple(min(255, v + 60) for v in col), star_points(cx, cy, 15, 6))


# ------------------------------------------------------------------ particles
class Particle:
    def __init__(self, x, y, vx, vy, color, size, life, grav=0.12):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.color, self.size = color, size
        self.life = self.max = life
        self.grav = grav

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.grav
        self.vx *= 0.98
        self.life -= 1

    def draw(self, surf):
        t = self.life / self.max
        r = max(1, int(self.size * t))
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), r)


# ------------------------------------------------------------------ game
class Game:
    BX = int(W * 0.27)
    SPACING = 320

    def __init__(self):
        self.high = load_high()
        self.t = 0
        self.scroll = 0.0
        self.sky_p = 0.0
        self.clouds = [[random.uniform(0, W), random.uniform(40, 300),
                        random.uniform(0.7, 1.5), random.uniform(0.15, 0.5)] for _ in range(7)]
        self.stars = [[random.uniform(0, W), random.uniform(0, GROUND_Y - 170),
                       random.choice([1, 1, 2]), random.uniform(0, 6.28)] for _ in range(80)]
        self.particles = []
        self.shake = 0
        self.flash = 0.0
        self.pulse = 0
        self.bx = W / 2
        self.prev_state = "ready"
        self.reset()
        self.state = "menu"

    # ---- state
    def reset(self):
        self.score = 0
        self.pipes = []
        self.by = H // 2 - 40
        self.vy = 0.0
        self.angle = 0.0
        self.wing_t = 0
        self.dead_t = 0
        self.panel_t = 0.0
        self.on_ground = False
        self.new_best = False
        self.sky_p %= 4
        if self.sky_p > 2:
            self.sky_p -= 4
        self.state = "ready"

    def speed(self):
        return min(5.4, 3.2 + self.score * 0.04)

    def action(self):
        if self.state == "menu":
            self.reset()
        elif self.state == "ready":
            self.state = "playing"
            self.flap()
        elif self.state == "playing":
            self.flap()
        elif self.state == "paused":
            self.state = self.prev_state
        elif self.state == "dead":
            if self.panel_t > 0.8:
                self.reset()

    def toggle_pause(self):
        if self.state in ("playing", "ready"):
            self.prev_state = self.state
            self.state = "paused"
        elif self.state == "paused":
            self.state = self.prev_state

    def flap(self):
        self.vy = -8.6
        self.wing_t = 0
        for _ in range(6):
            self.particles.append(Particle(
                self.bx - 16, self.by + 8,
                -random.uniform(0.6, 2.4), random.uniform(-0.5, 1.2),
                (255, 255, 255), random.uniform(3, 6), random.randint(16, 26), grav=0.02))

    def die(self, hit_ground=False):
        self.state = "dead"
        self.flash = 1.0
        self.shake = 14
        self.dead_t = 0
        self.on_ground = hit_ground
        self.vy = 0 if hit_ground else -4
        if self.score > self.high:
            self.high = self.score
            self.new_best = True
            save_high(self.high)
        for _ in range(22):
            a = random.uniform(0, math.tau)
            s = random.uniform(1.5, 6)
            col = random.choice([(255, 215, 60), (255, 160, 40), (255, 255, 255), (255, 120, 60)])
            self.particles.append(Particle(self.bx, self.by, math.cos(a) * s, math.sin(a) * s - 1,
                                           col, random.uniform(3, 7), random.randint(25, 45), 0.2))

    def spawn_pipe(self, x):
        gap = max(155, 195 - self.score * 1.5)
        amp = 0
        if self.score >= 8 and random.random() < 0.45:
            amp = random.uniform(25, 60)
        margin = 70
        lo = margin + gap / 2 + amp
        hi = GROUND_Y - margin - gap / 2 - amp
        self.pipes.append({"x": x, "cy": random.uniform(lo, hi), "gap": gap, "amp": amp,
                           "ph": random.uniform(0, 6.28), "passed": False})

    def pipe_center(self, p):
        return p["cy"] + math.sin(self.t * 0.035 + p["ph"]) * p["amp"]

    def pipe_rects(self, p):
        cy = self.pipe_center(p)
        gt = int(cy - p["gap"] / 2)
        gb = int(cy + p["gap"] / 2)
        x = int(p["x"])
        cx = x - (CAP_W - PIPE_W) // 2
        return [pygame.Rect(x, -10, PIPE_W, gt - CAP_H + 10),
                pygame.Rect(cx, gt - CAP_H, CAP_W, CAP_H),
                pygame.Rect(cx, gb, CAP_W, CAP_H),
                pygame.Rect(x, gb + CAP_H, PIPE_W, H)]

    # ---- update
    def update(self):
        self.t += 1
        self.sky_p += (self.score / 10 - self.sky_p) * 0.012
        for cl in self.clouds:
            cl[0] -= cl[3]
            if cl[0] < -170:
                cl[0] = W + 170
                cl[1] = random.uniform(40, 300)
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]
        if self.shake > 0:
            self.shake -= 1
        if self.flash > 0:
            self.flash = max(0.0, self.flash - 0.06)
        if self.pulse > 0:
            self.pulse -= 1

        if self.state == "paused":
            return

        tx = W / 2 if self.state == "menu" else self.BX
        self.bx += (tx - self.bx) * 0.08

        if self.state in ("menu", "ready"):
            self.scroll += 1.6
            base = 350 if self.state == "menu" else H // 2 - 40
            self.by += (base + math.sin(self.t * 0.08) * 9 - self.by) * 0.15
            self.angle = math.sin(self.t * 0.08) * -5
            self.wing_t += 1
        elif self.state == "playing":
            self.update_play()
        elif self.state == "dead":
            self.update_dead()

    def update_play(self):
        sp = self.speed()
        self.scroll += sp
        self.vy = min(self.vy + 0.5, 12)
        self.by += self.vy
        if self.by < 16:
            self.by = 16
            self.vy = max(self.vy, 0)
        target = max(-80, min(28, -self.vy * 3.6))
        self.angle += (target - self.angle) * 0.3
        self.wing_t += 1

        for p in self.pipes:
            p["x"] -= sp
        self.pipes = [p for p in self.pipes if p["x"] > -CAP_W]
        if not self.pipes:
            self.spawn_pipe(W + 60)
        elif self.pipes[-1]["x"] + self.SPACING < W + 40:
            self.spawn_pipe(self.pipes[-1]["x"] + self.SPACING)

        r = 12
        for p in self.pipes:
            if not p["passed"] and p["x"] + PIPE_W / 2 < self.bx:
                p["passed"] = True
                self.score += 1
                self.pulse = 10
            for rect in self.pipe_rects(p):
                if circle_rect(self.bx, self.by, r, rect):
                    self.die()
                    return
        if self.by + r >= GROUND_Y:
            self.by = GROUND_Y - r
            self.die(hit_ground=True)

    def update_dead(self):
        self.dead_t += 1
        if not self.on_ground:
            self.vy += 0.7
            self.by += self.vy
            self.angle += (-90 - self.angle) * 0.12
            if self.by >= GROUND_Y - 12:
                self.by = GROUND_Y - 12
                self.vy = 0
                self.on_ground = True
                self.shake = max(self.shake, 6)
        if self.on_ground or self.dead_t > 40:
            self.panel_t = min(1.0, self.panel_t + 0.045)

    # ---- draw: background
    def draw_background(self, c):
        top, bot, w = sky(self.sky_p)
        for y in range(0, H, 5):
            pygame.draw.rect(c, lerp_color(top, bot, y / H), (0, y, W, 5))

        # sun
        sun_vis = clamp(1 - w * 1.7)
        if sun_vis > 0.02:
            sx, sy = W - 170, 110 + (1 - sun_vis) * 150
            glow(c, (255, 215, 110), (sx, int(sy)), 120, 100 * sun_vis)
            col = lerp_color(lerp_color(top, bot, sy / H), (255, 226, 120), sun_vis)
            pygame.draw.circle(c, col, (sx, int(sy)), 44)
        # moon
        moon_vis = clamp((w - 0.35) / 0.65)
        if moon_vis > 0.02:
            mx, my = 170, 260 - moon_vis * 150
            glow(c, (170, 190, 255), (mx, int(my)), 110, 80 * moon_vis)
            sky_col = lerp_color(top, bot, my / H)
            mcol = lerp_color(sky_col, (245, 245, 255), moon_vis)
            pygame.draw.circle(c, mcol, (mx, int(my)), 34)
            crater = lerp_color(mcol, (200, 205, 228), 0.7)
            for dx, dy, r in ((-10, -8, 7), (11, 5, 5), (-4, 14, 4)):
                pygame.draw.circle(c, crater, (mx + dx, int(my) + dy), r)
        # stars
        if w > 0.3:
            vis = clamp((w - 0.3) / 0.7)
            for x, y, sz, ph in self.stars:
                b = vis * (0.65 + 0.35 * math.sin(self.t * 0.05 + ph))
                col = lerp_color(lerp_color(top, bot, y / H), (255, 255, 255), b)
                pygame.draw.circle(c, col, (int(x), int(y)), sz)

        # clouds
        ccol = lerp_color((255, 255, 255), (75, 85, 140), w * 1.1)
        scol = lerp_color((205, 222, 245), (50, 58, 110), w * 1.1)
        puffs = [(0, 0, 28), (30, -12, 34), (64, 0, 28), (32, 8, 30), (-22, 10, 20), (90, 10, 20)]
        for x, y, s, _ in self.clouds:
            for col, off in ((scol, 7), (ccol, 0)):
                for dx, dy, r in puffs:
                    pygame.draw.circle(c, col, (int(x + dx * s), int(y + dy * s + off)), int(r * s))

        # hills (parallax)
        far = lerp_color((118, 208, 196), (28, 46, 92), w)
        near = lerp_color((88, 190, 120), (22, 62, 76), w)
        self.hills(c, self.scroll * 0.12, GROUND_Y - 130, 42, 0.006, far)
        self.hills(c, self.scroll * 0.3, GROUND_Y - 60, 30, 0.011, near)

        # bushes
        bush = lerp_color((66, 168, 84), (18, 66, 62), w)
        off = self.scroll * 0.6
        base_idx = int(off // 70)
        for i in range(-1, W // 70 + 3):
            idx = i + base_idx
            x = i * 70 - (off % 70)
            r = 18 + (idx * 37 % 11)
            pygame.draw.circle(c, bush, (int(x), GROUND_Y - 4), r)
        return w

    def hills(self, c, off, base, amp, freq, col):
        pts = [(0, GROUND_Y + 5)]
        for x in range(0, W + 13, 12):
            xx = x + off
            y = base + math.sin(xx * freq) * amp + math.sin(xx * freq * 2.3 + 1.0) * amp * 0.4
            pts.append((x, y))
        pts.append((W, GROUND_Y + 5))
        pygame.draw.polygon(c, col, pts)

    def draw_pipes(self, c):
        for p in self.pipes:
            cy = self.pipe_center(p)
            gt = int(cy - p["gap"] / 2)
            gb = int(cy + p["gap"] / 2)
            x = int(p["x"])
            cx = x - (CAP_W - PIPE_W) // 2
            if gt - CAP_H > 0:
                c.blit(PIPE_BODY, (x, 0), (0, 0, PIPE_W, gt - CAP_H))
            c.blit(PIPE_CAP, (cx, gt - CAP_H))
            c.blit(PIPE_CAP, (cx, gb))
            c.blit(PIPE_BODY, (x, gb + CAP_H), (0, 0, PIPE_W, GROUND_Y - gb - CAP_H + 10))

    def draw_ground(self, c, w):
        grass = lerp_color((112, 214, 72), (34, 98, 62), w)
        stripe = lerp_color((92, 190, 56), (28, 82, 52), w)
        edge = lerp_color((60, 130, 44), (18, 56, 40), w)
        dirt = lerp_color((222, 200, 132), (96, 84, 76), w)
        dirt2 = lerp_color((200, 176, 108), (80, 70, 64), w)
        pygame.draw.rect(c, dirt, (0, GROUND_Y, W, H - GROUND_Y))
        for i in range(4):
            y = GROUND_Y + 36 + i * 18
            pygame.draw.line(c, dirt2, (0, y), (W, y), 2)
        pygame.draw.rect(c, grass, (0, GROUND_Y, W, 22))
        off = self.scroll % 40
        for x in range(-40, W + 40, 40):
            xx = x - off
            pygame.draw.polygon(c, stripe, [(xx + 12, GROUND_Y), (xx + 32, GROUND_Y),
                                            (xx + 20, GROUND_Y + 22), (xx, GROUND_Y + 22)])
        pygame.draw.line(c, edge, (0, GROUND_Y), (W, GROUND_Y), 3)
        pygame.draw.line(c, edge, (0, GROUND_Y + 22), (W, GROUND_Y + 22), 3)

    def draw_bird(self, c):
        if self.state == "dead":
            idx = 1
        elif self.state == "playing" and self.vy > 5:
            idx = 1
        else:
            idx = (0, 1, 2, 1)[(self.wing_t // 4) % 4]
        scale = 1 + 0.5 * clamp((W / 2 - self.bx) / (W / 2 - self.BX))
        img = pygame.transform.rotozoom(BIRD[idx], self.angle, scale)
        c.blit(img, img.get_rect(center=(int(self.bx), int(self.by))))

    # ---- draw: UI
    def draw_score(self, c):
        scale = 1 + 0.3 * (self.pulse / 10)
        otext(c, str(self.score), f_score, center=(W // 2, 90), width=5, scale=scale)

    def draw_ready(self, c):
        otext(c, "GET READY!", f_big, center=(W // 2, 150), color=(255, 225, 90),
              outline=(100, 55, 25), width=5)
        a = 170 + int(85 * math.sin(self.t * 0.12))
        otext(c, "SPACE / CLICK karke udo", f_mid, center=(W // 2, 410), alpha=a)
        # chhota tap icon: upar neeche hota hua arrow
        ay = 460 + int(math.sin(self.t * 0.15) * 6)
        pygame.draw.polygon(c, (255, 255, 255), [(W // 2 - 14, ay), (W // 2 + 14, ay), (W // 2, ay - 18)])
        pygame.draw.polygon(c, (60, 40, 70), [(W // 2 - 14, ay), (W // 2 + 14, ay), (W // 2, ay - 18)], 3)

    def draw_menu(self, c):
        bob = int(math.sin(self.t * 0.05) * 6)
        otext(c, "FLAPPY", f_title, center=(W // 2, 110 + bob), color=(255, 218, 70),
              outline=(100, 55, 25), width=6)
        otext(c, "BIRD", f_title, center=(W // 2, 215 - bob), color=(255, 130, 60),
              outline=(100, 40, 25), width=6)
        otext(c, f"BEST  {self.high}", f_mid, center=(W // 2, 450), color=(255, 232, 140))
        a = 170 + int(85 * math.sin(self.t * 0.1))
        otext(c, "SPACE ya CLICK dabao - start!", f_mid, center=(W // 2, 505), alpha=a)
        otext(c, "F = fullscreen     P = pause     Q = quit", f_small,
              center=(W // 2, GROUND_Y + 52), width=2)

    def draw_gameover(self, c):
        t = self.panel_t
        if t <= 0:
            return
        e = 1 - (1 - t) ** 3
        pw, ph = 480, 250
        cy = int(lerp(H + ph, H // 2 + 20, e))
        px = W // 2 - pw // 2
        rect = pygame.Rect(px, cy - ph // 2, pw, ph)

        otext(c, "GAME OVER", f_big, center=(W // 2, rect.top - 55), color=(255, 120, 70),
              outline=(80, 30, 30), width=5, alpha=int(255 * clamp(t * 2)))

        pygame.draw.rect(c, (0, 0, 0), rect.move(0, 8), border_radius=22)
        pygame.draw.rect(c, (236, 226, 170), rect, border_radius=22)
        pygame.draw.rect(c, (84, 56, 71), rect, 5, border_radius=22)
        pygame.draw.rect(c, (250, 245, 205), rect.inflate(-14, -14), 2, border_radius=17)

        draw_medal(c, px + 110, cy, self.score)

        rx = px + pw - 36
        otext(c, "SCORE", f_small, topright=(rx, cy - 88), color=(214, 120, 50),
              outline=(236, 226, 170), width=0, scale=1.0)
        otext(c, str(self.score), f_big, topright=(rx, cy - 66), width=4)
        otext(c, "BEST", f_small, topright=(rx, cy + 8), color=(214, 120, 50),
              outline=(236, 226, 170), width=0)
        otext(c, str(self.high), f_big, topright=(rx, cy + 30), width=4)
        if self.new_best:
            tag = pygame.Rect(0, 0, 62, 26)
            tag.center = (px + 200, cy + 22)
            pygame.draw.rect(c, (230, 60, 60), tag, border_radius=8)
            pygame.draw.rect(c, (120, 20, 30), tag, 2, border_radius=8)
            otext(c, "NEW!", f_tiny, center=tag.center, outline=(120, 20, 30), width=1, shadow=False) \
                if False else otext(c, "NEW!", f_tiny, center=tag.center, outline=(120, 20, 30), width=1)

        if t > 0.8:
            a = 170 + int(85 * math.sin(self.t * 0.12))
            otext(c, "SPACE / CLICK = dobara khelo", f_mid, center=(W // 2, rect.bottom + 48), alpha=a)
            otext(c, "Q = quit", f_small, center=(W // 2, rect.bottom + 82), width=2, alpha=a)

    def draw_pause(self, c):
        ov = pygame.Surface((W, H), pygame.SRCALPHA)
        ov.fill((5, 5, 25, 150))
        c.blit(ov, (0, 0))
        otext(c, "PAUSED", f_title, center=(W // 2, H // 2 - 40), color=(255, 218, 70),
              outline=(100, 55, 25), width=6)
        otext(c, "P / ESC / SPACE = resume", f_mid, center=(W // 2, H // 2 + 50))
        otext(c, "F = fullscreen      Q = quit", f_small, center=(W // 2, H // 2 + 95), width=2)

    # ---- draw: main
    def draw(self):
        c = canvas
        w = self.draw_background(c)
        st = self.prev_state if self.state == "paused" else self.state

        self.draw_pipes(c)
        self.draw_ground(c, w)

        # raat mein halka andhera (bird aur UI par nahi)
        NIGHT.fill((10, 15, 50, int(60 * clamp((w - 0.3) / 0.7))))
        c.blit(NIGHT, (0, 0))

        for p in self.particles:
            p.draw(c)
        self.draw_bird(c)

        if st == "menu":
            self.draw_menu(c)
        elif st == "ready":
            self.draw_ready(c)
        elif st == "playing":
            self.draw_score(c)
        elif st == "dead":
            if self.panel_t < 0.15:
                self.draw_score(c)
            self.draw_gameover(c)
        if self.state == "paused":
            self.draw_pause(c)

        if self.flash > 0:
            fl = pygame.Surface((W, H))
            fl.fill((255, 255, 255))
            fl.set_alpha(int(190 * self.flash))
            c.blit(fl, (0, 0))

        ox = oy = 0
        if self.shake > 0:
            ox = random.randint(-self.shake, self.shake) // 2
            oy = random.randint(-self.shake, self.shake) // 2
        screen.fill((0, 0, 0))
        screen.blit(c, (ox, oy))
        pygame.display.flip()


# ------------------------------------------------------------------ main
def quit_game(g):
    save_high(g.high)
    pygame.quit()
    sys.exit()


def main():
    g = Game()
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                quit_game(g)
            elif e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_F11, pygame.K_f):
                    toggle_fullscreen()
                elif e.key == pygame.K_q and g.state in ("menu", "paused", "dead"):
                    quit_game(g)
                elif e.key in (pygame.K_p, pygame.K_ESCAPE):
                    g.toggle_pause()
                elif e.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    g.action()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                g.action()
        g.update()
        g.draw()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
