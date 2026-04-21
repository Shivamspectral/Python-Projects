import pygame
import random
import math
import sys

# Initialize
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 900, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🧟 ZOMBIE SLAYER")

clock = pygame.time.Clock()
FPS = 60

# ── Colors ──────────────────────────────────────────────────────────────────
BLACK      = (0, 0, 0)
WHITE      = (255, 255, 255)
RED        = (220, 30, 30)
DARK_RED   = (140, 0, 0)
GREEN      = (50, 200, 80)
DARK_GREEN = (20, 100, 30)
LIME       = (150, 255, 50)
GRAY       = (80, 80, 80)
DARK_GRAY  = (40, 40, 40)
ORANGE     = (255, 140, 0)
YELLOW     = (255, 230, 0)
BG_COLOR   = (15, 20, 10)
GRID_COLOR = (25, 35, 18)
BLOOD_RED  = (160, 0, 0)
PURPLE     = (120, 0, 180)

# ── Fonts ────────────────────────────────────────────────────────────────────
font_big   = pygame.font.SysFont("Courier New", 52, bold=True)
font_med   = pygame.font.SysFont("Courier New", 28, bold=True)
font_small = pygame.font.SysFont("Courier New", 18)

# ── Utility ──────────────────────────────────────────────────────────────────
def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def norm(dx, dy):
    d = math.hypot(dx, dy)
    return (dx / d, dy / d) if d else (0, 0)

# ── Particle ─────────────────────────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color, vx=None, vy=None, life=30, size=4):
        self.x, self.y = x, y
        self.color = color
        self.vx = vx if vx is not None else random.uniform(-4, 4)
        self.vy = vy if vy is not None else random.uniform(-4, 4)
        self.life = life
        self.max_life = life
        self.size = size

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.15  # gravity
        self.vx *= 0.95
        self.life -= 1

    def draw(self, surf):
        alpha = self.life / self.max_life
        r = max(1, int(self.size * alpha))
        color = tuple(int(c * alpha) for c in self.color)
        pygame.draw.circle(surf, color, (int(self.x), int(self.y)), r)

# ── Bullet ───────────────────────────────────────────────────────────────────
class Bullet:
    SPEED = 14
    RADIUS = 5

    def __init__(self, x, y, dx, dy):
        self.x, self.y = x, y
        nx, ny = norm(dx, dy)
        self.vx, self.vy = nx * self.SPEED, ny * self.SPEED
        self.alive = True
        self.trail = []

    def update(self):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop(0)
        self.x += self.vx
        self.y += self.vy
        if not (0 <= self.x <= WIDTH and 0 <= self.y <= HEIGHT):
            self.alive = False

    def draw(self, surf):
        for i, (tx, ty) in enumerate(self.trail):
            alpha = (i + 1) / len(self.trail)
            r = max(1, int(self.RADIUS * alpha * 0.6))
            c = int(255 * alpha)
            pygame.draw.circle(surf, (c, c, 80), (int(tx), int(ty)), r)
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), self.RADIUS)

# ── Zombie ────────────────────────────────────────────────────────────────────
class Zombie:
    BASE_HP    = 3
    BASE_SPEED = 1.2
    RADIUS     = 18

    def __init__(self, wave):
        # Spawn on edges
        side = random.choice(['top', 'bottom', 'left', 'right'])
        if side == 'top':    self.x, self.y = random.randint(0, WIDTH), -30
        elif side == 'bottom': self.x, self.y = random.randint(0, WIDTH), HEIGHT + 30
        elif side == 'left': self.x, self.y = -30, random.randint(0, HEIGHT)
        else:                self.x, self.y = WIDTH + 30, random.randint(0, HEIGHT)

        self.hp       = self.BASE_HP + wave // 2
        self.max_hp   = self.hp
        self.speed    = self.BASE_SPEED + wave * 0.07 + random.uniform(-0.2, 0.2)
        self.alive    = True
        self.wobble   = random.uniform(0, math.pi * 2)
        self.color    = (random.randint(40, 90), random.randint(100, 160), random.randint(40, 90))
        self.flash    = 0

    def update(self, px, py):
        self.wobble += 0.15
        dx, dy = px - self.x, py - self.y
        nx, ny = norm(dx, dy)
        self.x += nx * self.speed + math.sin(self.wobble) * 0.5
        self.y += ny * self.speed + math.cos(self.wobble * 0.7) * 0.5
        if self.flash > 0:
            self.flash -= 1

    def hit(self, dmg=1):
        self.hp -= dmg
        self.flash = 8
        if self.hp <= 0:
            self.alive = False

    def draw(self, surf):
        x, y = int(self.x), int(self.y)
        R = self.RADIUS
        body_col = (255, 80, 80) if self.flash > 0 else self.color

        # Body
        pygame.draw.circle(surf, DARK_GRAY, (x, y), R + 2)
        pygame.draw.circle(surf, body_col, (x, y), R)

        # Eyes
        for ex in [-6, 6]:
            pygame.draw.circle(surf, RED, (x + ex, y - 4), 4)
            pygame.draw.circle(surf, (255, 200, 200), (x + ex, y - 4), 2)

        # Mouth (jagged)
        for i in range(-4, 5, 2):
            yy = y + 6 + (2 if i % 4 == 0 else -1)
            pygame.draw.circle(surf, BLACK, (x + i, yy), 2)

        # HP bar
        bar_w = R * 2
        hp_ratio = self.hp / self.max_hp
        pygame.draw.rect(surf, DARK_RED, (x - R, y - R - 10, bar_w, 5))
        pygame.draw.rect(surf, LIME, (x - R, y - R - 10, int(bar_w * hp_ratio), 5))

# ── Player ────────────────────────────────────────────────────────────────────
class Player:
    SPEED  = 4
    RADIUS = 16

    def __init__(self):
        self.x, self.y   = WIDTH // 2, HEIGHT // 2
        self.hp           = 5
        self.max_hp       = 5
        self.alive        = True
        self.shoot_cd     = 0
        self.shoot_delay  = 15
        self.invincible   = 0
        self.angle        = 0

    def update(self, keys, mx, my):
        dx = dy = 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= self.SPEED
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += self.SPEED
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= self.SPEED
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += self.SPEED
        if dx and dy:
            dx *= 0.707; dy *= 0.707
        self.x = max(self.RADIUS, min(WIDTH  - self.RADIUS, self.x + dx))
        self.y = max(self.RADIUS, min(HEIGHT - self.RADIUS, self.y + dy))
        self.angle = math.atan2(my - self.y, mx - self.x)
        if self.shoot_cd  > 0: self.shoot_cd  -= 1
        if self.invincible > 0: self.invincible -= 1

    def take_damage(self):
        if self.invincible > 0:
            return False
        self.hp -= 1
        self.invincible = 60
        if self.hp <= 0:
            self.alive = False
        return True

    def draw(self, surf):
        x, y = int(self.x), int(self.y)
        R = self.RADIUS

        # Blink when invincible
        if self.invincible > 0 and (self.invincible // 5) % 2 == 0:
            return

        # Body
        pygame.draw.circle(surf, (30, 100, 200), (x, y), R)
        pygame.draw.circle(surf, (80, 160, 255), (x, y), R - 4)

        # Gun barrel
        gx = x + int(math.cos(self.angle) * (R + 10))
        gy = y + int(math.sin(self.angle) * (R + 10))
        pygame.draw.line(surf, GRAY, (x, y), (gx, gy), 5)
        pygame.draw.circle(surf, DARK_GRAY, (gx, gy), 4)

        # Eyes (always face cursor)
        ex = x + int(math.cos(self.angle) * 7)
        ey = y + int(math.sin(self.angle) * 7)
        pygame.draw.circle(surf, WHITE, (ex, ey), 5)
        pygame.draw.circle(surf, BLACK, (ex + int(math.cos(self.angle) * 2),
                                         ey + int(math.sin(self.angle) * 2)), 3)

# ── Blood splat ───────────────────────────────────────────────────────────────
blood_splats = []  # list of (x, y, r, alpha)

def add_splat(x, y):
    for _ in range(6):
        ox = random.randint(-20, 20)
        oy = random.randint(-20, 20)
        r  = random.randint(4, 14)
        blood_splats.append([x + ox, y + oy, r, 180])

def draw_splats(surf):
    for s in blood_splats:
        if s[3] > 0:
            c = (min(255, 160), 0, 0)
            pygame.draw.circle(surf, c, (s[0], s[1]), s[2])

# ── Draw grid background ──────────────────────────────────────────────────────
def draw_background(surf):
    surf.fill(BG_COLOR)
    for x in range(0, WIDTH, 50):
        pygame.draw.line(surf, GRID_COLOR, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, 50):
        pygame.draw.line(surf, GRID_COLOR, (0, y), (WIDTH, y))

# ── HUD ───────────────────────────────────────────────────────────────────────
def draw_hud(surf, player, score, wave, kills_left):
    # HP bar
    for i in range(player.max_hp):
        col = RED if i < player.hp else DARK_GRAY
        pygame.draw.rect(surf, col, (15 + i * 30, 15, 24, 24), border_radius=4)
        pygame.draw.rect(surf, WHITE, (15 + i * 30, 15, 24, 24), 2, border_radius=4)

    # Score
    sc = font_med.render(f"SCORE: {score}", True, LIME)
    surf.blit(sc, (WIDTH - sc.get_width() - 15, 10))

    # Wave
    wv = font_med.render(f"WAVE {wave}", True, ORANGE)
    surf.blit(wv, (WIDTH // 2 - wv.get_width() // 2, 10))

    # Zombies left
    zl = font_small.render(f"Zombies left: {kills_left}", True, (180, 180, 180))
    surf.blit(zl, (WIDTH // 2 - zl.get_width() // 2, 40))

    # Controls hint (first few seconds)
    hint = font_small.render("WASD / Arrows = Move  |  Mouse = Aim  |  Click = Shoot", True, GRAY)
    surf.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 24))

# ── Screens ───────────────────────────────────────────────────────────────────
def draw_start_screen(surf):
    draw_background(surf)
    title = font_big.render("🧟 ZOMBIE SLAYER", True, LIME)
    sub   = font_med.render("Click or press SPACE to start", True, WHITE)
    ctrl  = font_small.render("WASD/Arrows = Move  |  Mouse Aim  |  Left Click = Shoot", True, GRAY)
    surf.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 80))
    surf.blit(sub,   (WIDTH // 2 - sub.get_width()   // 2, HEIGHT // 2 + 10))
    surf.blit(ctrl,  (WIDTH // 2 - ctrl.get_width()  // 2, HEIGHT // 2 + 60))
    pygame.display.flip()

def draw_game_over(surf, score, wave):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    surf.blit(overlay, (0, 0))
    go   = font_big.render("YOU DIED", True, RED)
    sc   = font_med.render(f"Score: {score}   Wave: {wave}", True, WHITE)
    rest = font_med.render("Press R to Restart or Q to Quit", True, GRAY)
    surf.blit(go,   (WIDTH // 2 - go.get_width()   // 2, HEIGHT // 2 - 80))
    surf.blit(sc,   (WIDTH // 2 - sc.get_width()   // 2, HEIGHT // 2))
    surf.blit(rest, (WIDTH // 2 - rest.get_width() // 2, HEIGHT // 2 + 60))
    pygame.display.flip()

def draw_wave_clear(surf, wave):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 120))
    surf.blit(overlay, (0, 0))
    txt = font_big.render(f"WAVE {wave} CLEARED!", True, YELLOW)
    sub = font_med.render("Next wave incoming...", True, WHITE)
    surf.blit(txt, (WIDTH // 2 - txt.get_width() // 2, HEIGHT // 2 - 40))
    surf.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2 + 30))
    pygame.display.flip()

# ── Main game ─────────────────────────────────────────────────────────────────
def spawn_wave(wave):
    count = 5 + wave * 3
    return [Zombie(wave) for _ in range(count)]

def game_loop():
    global blood_splats
    blood_splats = []

    player    = Player()
    bullets   = []
    particles = []
    zombies   = []
    score     = 0
    wave      = 1
    zombies   = spawn_wave(wave)
    wave_timer = 0  # countdown between waves

    state = "playing"  # playing | wave_clear | game_over

    pygame.mouse.set_visible(False)

    while True:
        dt = clock.tick(FPS)
        mx, my = pygame.mouse.get_pos()
        keys   = pygame.key.get_pressed()

        # ── Events ──────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and state == "game_over":
                    return "restart"
                if event.key == pygame.K_q and state == "game_over":
                    pygame.quit(); sys.exit()

        # ── Update ──────────────────────────────────────────────────────────
        if state == "playing":
            player.update(keys, mx, my)

            # Shoot
            if pygame.mouse.get_pressed()[0] and player.shoot_cd == 0:
                dx = mx - player.x
                dy = my - player.y
                bullets.append(Bullet(player.x, player.y, dx, dy))
                player.shoot_cd = player.shoot_delay
                # Muzzle flash particles
                for _ in range(5):
                    particles.append(Particle(player.x, player.y, YELLOW,
                                              life=10, size=3))

            # Update bullets
            for b in bullets:
                b.update()
            bullets = [b for b in bullets if b.alive]

            # Update zombies
            for z in zombies:
                z.update(player.x, player.y)
                # Zombie hits player
                if dist((z.x, z.y), (player.x, player.y)) < z.RADIUS + player.RADIUS:
                    if player.take_damage():
                        for _ in range(12):
                            particles.append(Particle(player.x, player.y, RED))
                        if not player.alive:
                            state = "game_over"

            # Bullet–zombie collision
            for b in bullets[:]:
                for z in zombies:
                    if z.alive and dist((b.x, b.y), (z.x, z.y)) < z.RADIUS + b.RADIUS:
                        z.hit()
                        b.alive = False
                        # Blood particles
                        for _ in range(10):
                            particles.append(Particle(z.x, z.y, BLOOD_RED, life=25, size=5))
                        if not z.alive:
                            score += 10
                            add_splat(int(z.x), int(z.y))
                        break

            zombies = [z for z in zombies if z.alive]
            bullets = [b for b in bullets if b.alive]

            # Particles
            for p in particles:
                p.update()
            particles = [p for p in particles if p.life > 0]

            # Wave cleared?
            if not zombies:
                state      = "wave_clear"
                wave_timer = FPS * 2  # 2-second pause

        elif state == "wave_clear":
            wave_timer -= 1
            if wave_timer <= 0:
                wave += 1
                zombies = spawn_wave(wave)
                state   = "playing"

        # ── Draw ────────────────────────────────────────────────────────────
        draw_background(screen)
        draw_splats(screen)

        for z in zombies:   z.draw(screen)
        for b in bullets:   b.draw(screen)
        for p in particles: p.draw(screen)
        player.draw(screen)

        draw_hud(screen, player, score, wave, len(zombies))

        # Custom crosshair
        pygame.draw.line(screen, WHITE, (mx - 10, my), (mx + 10, my), 2)
        pygame.draw.line(screen, WHITE, (mx, my - 10), (mx, my + 10), 2)
        pygame.draw.circle(screen, WHITE, (mx, my), 8, 2)

        if state == "wave_clear":
            draw_wave_clear(screen, wave - 1)
        elif state == "game_over":
            draw_game_over(screen, score, wave)

        pygame.display.flip()

# ── Entry ─────────────────────────────────────────────────────────────────────
def main():
    # Start screen
    screen.fill(BG_COLOR)
    draw_start_screen(screen)
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                waiting = False

    while True:
        result = game_loop()
        if result != "restart":
            break

    pygame.quit()

if __name__ == "__main__":
    main()