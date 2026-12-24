
import pygame
import math
import random
import sys

pygame.init()

W, H = 1920, 1080
screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
pygame.display.set_caption("TOKYO GHOUL // CHRISTMAS 2026")
clock = pygame.time.Clock()

# Cores
BLACK = (5, 4, 12)
RED = (255, 20, 55)
PURPLE = (160, 35, 255)
CYAN = (0, 230, 255)
WHITE = (235, 240, 255)
GREEN = (8, 48, 34)

font_big = pygame.font.SysFont("serif", 65, bold=True)
font_small = pygame.font.SysFont("serif", 25)

snow = [
    [random.randint(0, W), random.randint(0, H),
     random.uniform(0.7, 3.5), random.randint(1, 4)]
    for _ in range(220)
]

particles = [
    [random.randint(0, W), random.randint(0, H),
     random.uniform(0.5, 2.0)]
    for _ in range(90)
]

def glow(surface, x, y, radius, color, strength=100):
    layer = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
    for r in range(radius * 2, 0, -5):
        alpha = int(strength * (1 - r / (radius * 2)) ** 2)
        pygame.draw.circle(
            layer, (*color, max(0, alpha)),
            (radius * 2, radius * 2), r
        )
    surface.blit(layer, (int(x - radius * 2), int(y - radius * 2)),
                 special_flags=pygame.BLEND_ADD)

def polygon_glow(points, color, width=2):
    pygame.draw.lines(screen, color, False, points, width)

def draw_background(t):
    screen.fill(BLACK)

    # Nebulosa
    for i in range(12):
        x = 250 + i * 140 + math.sin(t * 0.2 + i) * 50
        y = 180 + math.cos(t * 0.3 + i) * 70
        glow(screen, x, y, 100, (65, 0, 35), 25)

    # Lua vermelha
    glow(screen, 1510, 190, 150, (255, 0, 45), 55)
    pygame.draw.circle(screen, (115, 12, 35), (1510, 190), 82)
    pygame.draw.circle(screen, (145, 18, 43), (1480, 165), 13)
    pygame.draw.circle(screen, (80, 5, 25), (1540, 215), 22)

    # Cidade ao fundo
    for i in range(25):
        x = i * 82
        bh = 150 + (i * 47 % 230)
        pygame.draw.rect(screen, (9, 10, 22),
                         (x, H - bh, 65, bh))
        for wy in range(H - bh + 20, H - 15, 30):
            for wx in range(x + 10, x + 60, 20):
                if random.random() > 0.985:
                    pygame.draw.rect(screen, (120, 25, 45),
                                     (wx, wy, 5, 8))

    # Chão
    pygame.draw.rect(screen, (8, 8, 17), (0, 950, W, 130))
    pygame.draw.line(screen, (50, 10, 35), (0, 950), (W, 950), 2)

def draw_tree(t):
    cx = W // 2
    top = 100
    bottom = 925

    # Brilho atrás da árvore
    glow(screen, cx, 540, 290, (0, 100, 65), 45)

    # Tronco
    pygame.draw.polygon(screen, (55, 25, 25), [
        (cx - 38, 810), (cx + 38, 810),
        (cx + 52, 965), (cx - 52, 965)
    ])

    # Camadas da árvore
    layers = 12
    for i in range(layers):
        y = top + i * 62
        width = 55 + i * 27
        points = [
            (cx, y),
            (cx - width, y + 115),
            (cx - width * 0.55, y + 100),
            (cx - width * 0.35, y + 145),
            (cx + width * 0.35, y + 145),
            (cx + width * 0.55, y + 100),
            (cx + width, y + 115)
        ]
        color = (5, 45 + i * 2, 30 + i)
        pygame.draw.polygon(screen, color, points)
        pygame.draw.lines(screen, (15, 95, 65), False,
                          points + [points[0]], 3)

        # Galhos e detalhes
        for side in [-1, 1]:
            for j in range(4):
                bx = cx + side * (width * (0.25 + j * 0.16))
                by = y + 55 + j * 16
                pygame.draw.line(screen, (12, 90, 55),
                                 (cx, y + 35), (bx, by), 5)

    # Espiral de luzes
    colors = [RED, PURPLE, CYAN, WHITE]
    points = []
    for i in range(260):
        p = i / 259
        y = top + p * 760
        width = 35 + p * 390
        angle = p * math.pi * 15 + t * 0.6
        x = cx + math.sin(angle) * width
        points.append((int(x), int(y)))

    pygame.draw.lines(screen, (70, 35, 70), False, points, 3)

    for i in range(0, len(points), 4):
        x, y = points[i]
        color = colors[(i // 4) % len(colors)]
        pulse = (math.sin(t * 4 + i * 0.15) + 1) / 2
        radius = 3 + pulse * 4
        glow(screen, x, y, 12, color, 90)
        pygame.draw.circle(screen, color, (x, y), int(radius))

    # Bolas de Natal
    for i in range(45):
        p = (i * 0.137) % 1
        y = top + 90 + p * 700
        width = 35 + p * 390
        angle = i * 2.4
        x = cx + math.sin(angle + t * 0.15) * width * 0.75
        color = colors[i % 4]
        glow(screen, x, y, 15, color, 70)
        pygame.draw.circle(screen, color, (int(x), int(y)), 7)
        pygame.draw.circle(screen, WHITE, (int(x - 2), int(y - 2)), 2)

    # Estrela animada
    star_y = 83 + math.sin(t * 2) * 5
    glow(screen, cx, star_y, 75, (255, 180, 20), 110)

    star = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        radius = 39 if i % 2 == 0 else 17
        star.append((
            cx + math.cos(angle) * radius,
            star_y + math.sin(angle) * radius
        ))
    pygame.draw.polygon(screen, (255, 215, 95), star)
    pygame.draw.polygon(screen, WHITE, star, 2)

def draw_mask(t):
    cx, cy = W // 2, 535
    glow(screen, cx, cy, 105, (255, 0, 35), 80)

    # Máscara estilizada
    mask = [
        (cx - 60, cy - 55),
        (cx + 60, cy - 55),
        (cx + 72, cy + 5),
        (cx + 35, cy + 75),
        (cx, cy + 95),
        (cx - 35, cy + 75),
        (cx - 72, cy + 5)
    ]
    pygame.draw.polygon(screen, (225, 220, 215), mask)
    pygame.draw.polygon(screen, (35, 8, 18), mask, 5)

    # Olhos vermelhos
    pulse = 180 + int(75 * math.sin(t * 5))
    for side in [-1, 1]:
        ex = cx + side * 32
        pygame.draw.ellipse(screen, (15, 0, 10),
                            (ex - 19, cy - 17, 38, 25))
        pygame.draw.ellipse(screen, (pulse, 0, 30),
                            (ex - 12, cy - 11, 24, 13))
        pygame.draw.circle(screen, WHITE, (ex, cy - 5), 3)

    # Linhas da máscara
    pygame.draw.line(screen, (70, 5, 20),
                     (cx, cy - 5), (cx, cy + 45), 5)
    pygame.draw.line(screen, (70, 5, 20),
                     (cx - 25, cy + 53), (cx + 25, cy + 53), 4)

def draw_snow():
    for flake in snow:
        x, y, speed, size = flake
        pygame.draw.circle(screen, (210, 220, 245),
                           (int(x), int(y)), size)
        flake[1] += speed
        flake[0] += math.sin(flake[1] * 0.01) * 0.8
        if flake[1] > H:
            flake[1] = -10
            flake[0] = random.randint(0, W)

def draw_particles(t):
    for p in particles:
        x, y, speed = p
        color = random.choice([(255, 20, 55), (0, 220, 255),
                               (170, 30, 255)])
        pygame.draw.circle(screen, color, (int(x), int(y)), 2)
        p[1] -= speed
        p[0] += math.sin(t + y * 0.01)
        if p[1] < 0:
            p[1] = H
            p[0] = random.randint(0, W)

def draw_text(t):
    title = font_big.render("TOKYO GHOUL CHRISTMAS", True, (220, 220, 235))
    subtitle = font_small.render(
        "MERRY CHRISTMAS 2026  //  THE ONE-EYED KING",
        True, (190, 40, 80)
    )

    screen.blit(title, title.get_rect(center=(W // 2, 1000)))
    screen.blit(subtitle, subtitle.get_rect(center=(W // 2, 1045)))

    glow(screen, W // 2, 1000, 180, (120, 0, 35), 25)

running = True
fullscreen = False
t = 0

while running:
    dt = clock.tick(60) / 1000
    t += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_f:
                fullscreen = not fullscreen
                if fullscreen:
                    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                else:
                    screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)

    draw_background(t)
    draw_tree(t)
    draw_mask(t)
    draw_particles(t)
    draw_snow()
    draw_text(t)

    pygame.display.flip()

pygame.quit()
sys.exit()
