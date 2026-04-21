import pygame
import sys
import random
import math
import json
import os

pygame.init()
pygame.mixer.init()

# ─── Constants ────────────────────────────────────────────────────────────────
WIDTH, HEIGHT = 900, 700
GRID_SIZE = 22
COLS = (WIDTH - 200) // GRID_SIZE   # right panel = 200px
ROWS = HEIGHT // GRID_SIZE
PLAY_W = COLS * GRID_SIZE
FPS = 60
SCORE_FILE = "snake_highscores.json"

# Colors
BLACK      = (0, 0, 0)
BG         = (8, 8, 18)
GRID_COL   = (18, 18, 35)
WHITE      = (240, 240, 255)
NEON_GREEN = (57, 255, 20)
NEON_CYAN  = (0, 255, 220)
NEON_PINK  = (255, 20, 147)
NEON_GOLD  = (255, 215, 0)
NEON_RED   = (255, 50, 50)
PANEL_BG   = (12, 12, 28)
SNAKE_HEAD = (100, 255, 180)
SNAKE_BODY = (30, 200, 120)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SNAKE  ///  NEON EDITION")
clock = pygame.time.Clock()

# ─── Fonts ────────────────────────────────────────────────────────────────────
try:
    font_big   = pygame.font.SysFont("couriernew", 52, bold=True)
    font_med   = pygame.font.SysFont("couriernew", 28, bold=True)
    font_small = pygame.font.SysFont("couriernew", 18)
    font_tiny  = pygame.font.SysFont("couriernew", 14)
except:
    font_big   = pygame.font.SysFont(None, 52)
    font_med   = pygame.font.SysFont(None, 28)
    font_small = pygame.font.SysFont(None, 18)
    font_tiny  = pygame.font.SysFont(None, 14)

# ─── High Score Persistence ───────────────────────────────────────────────────
def load_scores():
    if os.path.exists(SCORE_FILE):
        try:
            with open(SCORE_FILE) as f:
                return json.load(f)
        except:
            pass
    return []

def save_score(score):
    scores = load_scores()
    scores.append(score)
    scores = sorted(scores, reverse=True)[:5]
    with open(SCORE_FILE, "w") as f:
        json.dump(scores, f)
    return scores

# ─── Particles ────────────────────────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color, burst=False):
        self.x = x
        self.y = y
        angle = random.uniform(0, math.tau)
        speed = random.uniform(2, 8) if burst else random.uniform(1, 4)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.randint(25, 55)
        self.max_life = self.life
        self.color = color
        self.size = random.uniform(2, 5) if burst else random.uniform(1.5, 3)
        self.gravity = 0.15

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.vx *= 0.97
        self.life -= 1

    def draw(self, surf, offset_x=0, offset_y=0):
        alpha = self.life / self.max_life
        r, g, b = self.color
        c = (int(r * alpha), int(g * alpha), int(b * alpha))
        s = max(1, int(self.size * alpha))
        pygame.draw.circle(surf, c, (int(self.x + offset_x), int(self.y + offset_y)), s)

# ─── Floating Score Text ──────────────────────────────────────────────────────
class FloatText:
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = 60
        self.max_life = 60

    def update(self):
        self.y -= 1.2
        self.life -= 1

    def draw(self, surf):
        alpha = self.life / self.max_life
        r, g, b = self.color
        c = (min(255, int(r)), min(255, int(g)), min(255, int(b)))
        txt = font_small.render(self.text, True, c)
        txt.set_alpha(int(255 * alpha))
        surf.blit(txt, (int(self.x), int(self.y)))

# ─── Screen Shake ─────────────────────────────────────────────────────────────
class ScreenShake:
    def __init__(self):
        self.duration = 0
        self.intensity = 0

    def trigger(self, intensity=6, duration=12):
        self.intensity = intensity
        self.duration = duration

    def get_offset(self):
        if self.duration > 0:
            self.duration -= 1
            ox = random.randint(-self.intensity, self.intensity)
            oy = random.randint(-self.intensity, self.intensity)
            return ox, oy
        return 0, 0

shake = ScreenShake()

# ─── Trail ────────────────────────────────────────────────────────────────────
class Trail:
    def __init__(self):
        self.points = []  # [(x, y, life)]

    def add(self, x, y):
        self.points.append([x, y, 20])

    def update(self):
        for p in self.points:
            p[2] -= 1
        self.points = [p for p in self.points if p[2] > 0]

    def draw(self, surf):
        for p in self.points:
            alpha = p[2] / 20
            r, g, b = SNAKE_BODY
            c = (int(r * alpha * 0.5), int(g * alpha * 0.5), int(b * alpha * 0.5))
            size = max(1, int(GRID_SIZE * 0.3 * alpha))
            pygame.draw.circle(surf, c, (p[0] + GRID_SIZE // 2, p[1] + GRID_SIZE // 2), size)

# ─── Food Types ───────────────────────────────────────────────────────────────
FOOD_TYPES = {
    "normal": {"color": NEON_PINK,  "pts": 10,  "symbol": "●", "prob": 0.70},
    "bonus":  {"color": NEON_GOLD,  "pts": 30,  "symbol": "★", "prob": 0.20},
    "mega":   {"color": NEON_CYAN,  "pts": 60,  "symbol": "◆", "prob": 0.08},
    "ultra":  {"color": (255,80,80),"pts": 100, "symbol": "✦", "prob": 0.02},
}

# ─── Helpers ──────────────────────────────────────────────────────────────────
def grid_to_px(col, row):
    return col * GRID_SIZE, row * GRID_SIZE

def draw_glow(surf, color, rect, radius=8, alpha_start=80):
    for i in range(radius, 0, -2):
        a = int(alpha_start * (i / radius) ** 2)
        r, g, b = color
        glow_surf = pygame.Surface((rect.width + i*2, rect.height + i*2), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (r, g, b, a),
                         (0, 0, rect.width + i*2, rect.height + i*2), border_radius=4)
        surf.blit(glow_surf, (rect.x - i, rect.y - i))

def draw_grid(surf):
    for c in range(COLS + 1):
        x = c * GRID_SIZE
        pygame.draw.line(surf, GRID_COL, (x, 0), (x, HEIGHT))
    for r in range(ROWS + 1):
        y = r * GRID_SIZE
        pygame.draw.line(surf, GRID_COL, (0, y), (PLAY_W, y))

def draw_panel(surf, score, high, lives, combo, level, speed_label):
    px = PLAY_W
    panel = pygame.Rect(px, 0, 200, HEIGHT)
    pygame.draw.rect(surf, PANEL_BG, panel)
    pygame.draw.line(surf, NEON_CYAN, (px, 0), (px, HEIGHT), 2)

    def label(text, y, color=WHITE, f=font_tiny):
        t = f.render(text, True, color)
        surf.blit(t, (px + 10, y))

    def value(text, y, color=NEON_GREEN, f=font_med):
        t = f.render(text, True, color)
        surf.blit(t, (px + 10, y))

    label("SCORE", 20)
    value(str(score), 38, NEON_GREEN)

    label("HIGH SCORE", 80)
    value(str(high), 98, NEON_GOLD)

    label("LEVEL", 145)
    value(str(level), 163, NEON_CYAN)

    label("SPEED", 205)
    value(speed_label, 223, NEON_PINK)

    label("COMBO", 270)
    combo_color = NEON_GOLD if combo >= 3 else WHITE
    value(f"x{combo}", 288, combo_color)

    label("LIVES", 340)
    hearts = "♥ " * lives
    value(hearts, 358, NEON_RED)

    # Controls hint
    hints = ["W/↑  UP", "S/↓  DOWN", "A/←  LEFT", "D/→  RIGHT", "P    PAUSE", "Q    QUIT"]
    for i, h in enumerate(hints):
        label(h, HEIGHT - 130 + i * 18, (100, 100, 160))

def pick_food_type():
    r = random.random()
    cumulative = 0
    for name, info in FOOD_TYPES.items():
        cumulative += info["prob"]
        if r <= cumulative:
            return name
    return "normal"

def spawn_food(snake):
    occupied = set(snake)
    while True:
        pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        if pos not in occupied:
            return pos, pick_food_type()

def pulse_alpha(t, speed=0.08, min_a=120, max_a=255):
    return int(min_a + (max_a - min_a) * (0.5 + 0.5 * math.sin(t * speed)))

# ─── Main Game ────────────────────────────────────────────────────────────────
def game():
    # State
    snake = [(COLS // 2, ROWS // 2), (COLS // 2 - 1, ROWS // 2), (COLS // 2 - 2, ROWS // 2)]
    direction = (1, 0)
    next_dir = (1, 0)
    food_pos, food_type = spawn_food(snake)

    score = 0
    high_scores = load_scores()
    high = high_scores[0] if high_scores else 0

    lives = 3
    combo = 0
    combo_timer = 0
    level = 1
    base_speed = 8
    move_timer = 0

    particles = []
    floats = []
    trail = Trail()

    paused = False
    t = 0

    # Special food timer
    food_timer = 0
    food_lifetime = 300  # frames before food changes type (not pos)

    while True:
        dt = clock.tick(FPS)
        t += 1

        # ── Events ──
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    paused = not paused
                if event.key == pygame.K_q:
                    pygame.quit(); sys.exit()
                if not paused:
                    if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                        next_dir = (0, -1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                        next_dir = (0, 1)
                    elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                        next_dir = (-1, 0)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                        next_dir = (1, 0)

        if paused:
            # Draw paused overlay
            ox, oy = shake.get_offset()
            draw_scene(screen, snake, food_pos, food_type, particles, trail, floats, t, ox, oy,
                       score, high, lives, combo, level, base_speed)
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))
            a = pulse_alpha(t, speed=0.12)
            txt = font_big.render("[ PAUSED ]", True, (*NEON_CYAN, a))
            screen.blit(txt, (PLAY_W // 2 - txt.get_width() // 2, HEIGHT // 2 - 30))
            hint = font_small.render("press P to resume", True, WHITE)
            screen.blit(hint, (PLAY_W // 2 - hint.get_width() // 2, HEIGHT // 2 + 40))
            pygame.display.flip()
            continue

        # ── Speed from level ──
        speed = base_speed + (level - 1) * 1.5
        move_timer += speed / FPS

        # ── Move snake ──
        moved = False
        if move_timer >= 1:
            move_timer -= 1
            moved = True
            direction = next_dir
            head = snake[0]
            new_head = ((head[0] + direction[0]) % COLS, (head[1] + direction[1]) % ROWS)

            # Collision with self
            if new_head in snake[1:]:
                lives -= 1
                shake.trigger(10, 20)
                # Burst particles at head
                hx, hy = grid_to_px(*snake[0])
                for _ in range(40):
                    particles.append(Particle(hx + GRID_SIZE//2, hy + GRID_SIZE//2, NEON_RED, burst=True))
                combo = 0
                if lives <= 0:
                    scores = save_score(score)
                    return game_over_screen(score, scores)
                # Reset snake smaller
                snake = [new_head]
                direction = (1, 0)
                next_dir = (1, 0)
                move_timer = 0
                continue

            snake.insert(0, new_head)

            # Eat food
            if new_head == food_pos:
                info = FOOD_TYPES[food_type]
                combo += 1
                combo_timer = 180
                pts = info["pts"] * max(1, combo // 2)
                score += pts
                if score > high:
                    high = score

                # Level up every 100 pts
                level = max(1, score // 100 + 1)

                # Particles burst at food
                fx, fy = grid_to_px(*food_pos)
                burst_color = info["color"]
                for _ in range(30 + combo * 5):
                    particles.append(Particle(fx + GRID_SIZE//2, fy + GRID_SIZE//2, burst_color, burst=True))

                # Float text
                label = f"+{pts}"
                if combo >= 3:
                    label += f"  x{combo} COMBO!"
                floats.append(FloatText(fx, fy - 10, label, burst_color))

                shake.trigger(3 + min(combo, 5), 8)
                food_pos, food_type = spawn_food(snake)
                food_timer = 0
            else:
                snake.pop()

            # Trail from tail tip before pop
            tx, ty = grid_to_px(*snake[-1])
            trail.add(tx, ty)

        # Combo decay
        if combo_timer > 0:
            combo_timer -= 1
        else:
            if combo > 0:
                combo = 0

        # Food type refresh (keeps position)
        food_timer += 1
        if food_timer >= food_lifetime:
            food_type = pick_food_type()
            food_timer = 0

        # ── Update effects ──
        particles = [p for p in particles if p.life > 0]
        for p in particles:
            p.update()
        trail.update()
        floats = [f for f in floats if f.life > 0]
        for f in floats:
            f.update()

        # ── Draw ──
        ox, oy = shake.get_offset()
        draw_scene(screen, snake, food_pos, food_type, particles, trail, floats, t, ox, oy,
                   score, high, lives, combo, level, base_speed + (level-1)*1.5)

        pygame.display.flip()


def draw_scene(surf, snake, food_pos, food_type, particles, trail, floats, t, ox, oy,
               score, high, lives, combo, level, speed):
    # Background
    surf.fill(BG)
    game_surf = pygame.Surface((PLAY_W, HEIGHT))
    game_surf.fill(BG)

    draw_grid(game_surf)
    trail.draw(game_surf)

    # Draw food
    fx, fy = grid_to_px(*food_pos)
    info = FOOD_TYPES[food_type]
    food_rect = pygame.Rect(fx + 2, fy + 2, GRID_SIZE - 4, GRID_SIZE - 4)
    # Pulsing glow
    pulse = 0.5 + 0.5 * math.sin(t * 0.12)
    draw_glow(game_surf, info["color"], food_rect, radius=10, alpha_start=int(60 + 40 * pulse))
    pygame.draw.rect(game_surf, info["color"], food_rect, border_radius=4)
    # Symbol
    sym = font_tiny.render(info["symbol"], True, BLACK)
    game_surf.blit(sym, (fx + GRID_SIZE//2 - sym.get_width()//2, fy + GRID_SIZE//2 - sym.get_height()//2))

    # Draw snake
    for i, (col, row) in enumerate(snake):
        x, y = grid_to_px(col, row)
        seg_rect = pygame.Rect(x + 1, y + 1, GRID_SIZE - 2, GRID_SIZE - 2)
        if i == 0:
            # Head
            draw_glow(game_surf, SNAKE_HEAD, seg_rect, radius=8, alpha_start=80)
            pygame.draw.rect(game_surf, SNAKE_HEAD, seg_rect, border_radius=5)
            # Eyes
            eye_offset = {(1,0):(10,4), (-1,0):(4,4), (0,-1):(4,4), (0,1):(4,10)}
            # just two dots
            pygame.draw.circle(game_surf, BLACK, (x + GRID_SIZE//2 - 3, y + GRID_SIZE//2 - 2), 2)
            pygame.draw.circle(game_surf, BLACK, (x + GRID_SIZE//2 + 3, y + GRID_SIZE//2 - 2), 2)
        else:
            # Body gradient: fade toward tail
            ratio = i / max(len(snake) - 1, 1)
            r = int(SNAKE_BODY[0] + (SNAKE_HEAD[0] - SNAKE_BODY[0]) * (1 - ratio) * 0.4)
            g = int(SNAKE_BODY[1] + (SNAKE_HEAD[1] - SNAKE_BODY[1]) * (1 - ratio) * 0.4)
            b = int(SNAKE_BODY[2] + (SNAKE_HEAD[2] - SNAKE_BODY[2]) * (1 - ratio) * 0.4)
            col_c = (r, g, b)
            shrink = int(ratio * 3)
            sr = pygame.Rect(x + 1 + shrink, y + 1 + shrink,
                             GRID_SIZE - 2 - shrink*2, GRID_SIZE - 2 - shrink*2)
            pygame.draw.rect(game_surf, col_c, sr, border_radius=4)

    # Particles
    for p in particles:
        p.draw(game_surf)

    # Float texts
    for f in floats:
        f.draw(game_surf)

    # Blit game surface with shake offset
    surf.blit(game_surf, (ox, oy))

    # Panel (no shake)
    speed_labels = ["SLOW","NORMAL","FAST","FASTER","HYPER","INSANE"]
    sidx = min(level - 1, len(speed_labels) - 1)
    draw_panel(surf, score, high, lives, combo, level, speed_labels[sidx])


# ─── Game Over Screen ─────────────────────────────────────────────────────────
def game_over_screen(score, scores):
    particles = []
    t = 0
    # Spawn burst
    cx, cy = PLAY_W // 2, HEIGHT // 2
    for _ in range(80):
        particles.append(Particle(cx, cy, random.choice([NEON_RED, NEON_PINK, NEON_GOLD]), burst=True))

    while True:
        clock.tick(FPS)
        t += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return game()
                if event.key == pygame.K_q:
                    pygame.quit(); sys.exit()

        screen.fill(BG)
        draw_grid(screen)

        # Update/draw particles
        particles = [p for p in particles if p.life > 0]
        for p in particles:
            p.update()
            p.draw(screen)

        # Scanline overlay
        for y in range(0, HEIGHT, 4):
            pygame.draw.line(screen, (0, 0, 0, 40), (0, y), (PLAY_W, y))

        # GAME OVER text with glow
        a = pulse_alpha(t, speed=0.1)
        go_txt = font_big.render("GAME OVER", True, NEON_RED)
        gx = PLAY_W // 2 - go_txt.get_width() // 2
        screen.blit(go_txt, (gx, HEIGHT // 2 - 120))

        score_txt = font_med.render(f"SCORE  {score}", True, NEON_GREEN)
        screen.blit(score_txt, (PLAY_W // 2 - score_txt.get_width() // 2, HEIGHT // 2 - 50))

        # Leaderboard
        lb_title = font_small.render("── TOP SCORES ──", True, NEON_CYAN)
        screen.blit(lb_title, (PLAY_W // 2 - lb_title.get_width() // 2, HEIGHT // 2))
        for i, s in enumerate(scores[:5]):
            medal = ["①","②","③","④","⑤"][i]
            col = [NEON_GOLD, (180,180,180), (200,130,60), WHITE, WHITE][i]
            entry = font_small.render(f"  {medal}  {s}", True, col)
            screen.blit(entry, (PLAY_W // 2 - entry.get_width() // 2, HEIGHT // 2 + 30 + i * 26))

        prompt = font_small.render("[R] RESTART    [Q] QUIT", True,
                                    (*WHITE, pulse_alpha(t, speed=0.08)))
        screen.blit(prompt, (PLAY_W // 2 - prompt.get_width() // 2, HEIGHT // 2 + 200))

        # Panel
        draw_panel(screen, score, scores[0] if scores else score, 0, 0, 1, "---")

        pygame.display.flip()


# ─── Title Screen ─────────────────────────────────────────────────────────────
def title_screen():
    particles = []
    t = 0
    # Demo snake positions
    demo_snake = [(10 + i, 10) for i in range(8)]

    while True:
        clock.tick(FPS)
        t += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                    return
                if event.key == pygame.K_q:
                    pygame.quit(); sys.exit()

        # Random ambient particles
        if random.random() < 0.3:
            px = random.randint(0, PLAY_W)
            py = random.randint(0, HEIGHT)
            col = random.choice([NEON_GREEN, NEON_CYAN, NEON_PINK])
            particles.append(Particle(px, py, col))

        particles = [p for p in particles if p.life > 0]
        for p in particles:
            p.update()

        screen.fill(BG)
        draw_grid(screen)

        for p in particles:
            p.draw(screen)

        # Animated title
        wave_y = 5 * math.sin(t * 0.06)
        title = font_big.render("S N A K E", True, NEON_GREEN)
        sub   = font_med.render("NEON  EDITION", True, NEON_CYAN)
        screen.blit(title, (PLAY_W // 2 - title.get_width() // 2, int(HEIGHT // 3 + wave_y)))
        screen.blit(sub,   (PLAY_W // 2 - sub.get_width() // 2,   HEIGHT // 3 + 70))

        a = pulse_alpha(t, speed=0.09)
        start_txt = font_small.render("PRESS  SPACE  TO  BEGIN", True, (*WHITE,))
        screen.blit(start_txt, (PLAY_W // 2 - start_txt.get_width() // 2, HEIGHT * 2 // 3))

        # Show top score
        scores = load_scores()
        if scores:
            hs = font_small.render(f"HIGH SCORE:  {scores[0]}", True, NEON_GOLD)
            screen.blit(hs, (PLAY_W // 2 - hs.get_width() // 2, HEIGHT * 2 // 3 + 40))

        hints = [
            "♥ 3 LIVES   ★ COMBO MULTIPLIERS   ◆ RARE FOOD",
            "WRAP-AROUND WALLS   SPEED INCREASES WITH LEVEL"
        ]
        for i, h in enumerate(hints):
            ht = font_tiny.render(h, True, (80, 120, 160))
            screen.blit(ht, (PLAY_W // 2 - ht.get_width() // 2, HEIGHT - 80 + i * 22))

        draw_panel(screen, 0, scores[0] if scores else 0, 3, 0, 1, "SLOW")
        pygame.display.flip()


# ─── Entry Point ──────────────────────────────────────────────────────────────
title_screen()
game()