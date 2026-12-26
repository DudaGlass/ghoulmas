"""A living Tokyo Ghoul Christmas night, rendered with Pygame CE."""

from __future__ import annotations

import math
import random
import sys
from dataclasses import dataclass
from functools import lru_cache

import pygame


WIDTH, HEIGHT = 1920, 1080
FPS = 60
BLACK = (5, 5, 11)
CRIMSON = (230, 18, 53)
PALE = (224, 225, 235)


@lru_cache(maxsize=96)
def glow_sprite(radius: int, color: tuple[int, int, int], peak_alpha: int = 105) -> pygame.Surface:
    """Create a reusable soft-edged additive glow."""
    diameter = max(4, radius * 4)
    sprite = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
    center = diameter // 2
    for ring in range(18, 0, -1):
        r = max(1, radius * ring // 9)
        alpha = int(peak_alpha * (1.0 - ring / 19) ** 2)
        pygame.draw.circle(sprite, (*color, alpha), (center, center), r)
    return sprite


def place_glow(
    target: pygame.Surface,
    x: float,
    y: float,
    radius: int,
    color: tuple[int, int, int],
    alpha: int = 105,
) -> None:
    sprite = glow_sprite(radius, color, alpha)
    target.blit(
        sprite,
        (round(x - sprite.get_width() / 2), round(y - sprite.get_height() / 2)),
        special_flags=pygame.BLEND_ADD,
    )


@dataclass(slots=True)
class Snowflake:
    x: float
    y: float
    speed: float
    size: int
    phase: float
    depth: float


@dataclass(slots=True)
class Ember:
    x: float
    y: float
    speed: float
    phase: float
    size: int


class Weather:
    """Depth-layered snow and embers with frame-rate-independent motion."""

    def __init__(self) -> None:
        rng = random.Random(1206)
        self.snow = [
            Snowflake(
                rng.uniform(0, WIDTH),
                rng.uniform(0, HEIGHT),
                rng.uniform(35, 155),
                rng.choice((1, 1, 2, 2, 3)),
                rng.uniform(0, math.tau),
                rng.uniform(0.35, 1.0),
            )
            for _ in range(460)
        ]
        self.embers = [
            Ember(
                rng.uniform(170, WIDTH - 170),
                rng.uniform(180, HEIGHT),
                rng.uniform(10, 36),
                rng.uniform(0, math.tau),
                rng.choice((1, 1, 2)),
            )
            for _ in range(105)
        ]

    def update(self, dt: float, elapsed: float) -> None:
        wind = math.sin(elapsed * 0.19) * 22 + math.sin(elapsed * 0.47) * 9
        for flake in self.snow:
            flake.y += flake.speed * dt
            flake.x += (wind * flake.depth + math.sin(elapsed * 0.9 + flake.phase) * 13) * dt
            if flake.y > HEIGHT + 8:
                flake.y = -8
                flake.x = random.uniform(0, WIDTH)
            if flake.x < -10:
                flake.x = WIDTH + 8
            elif flake.x > WIDTH + 10:
                flake.x = -8

        for ember in self.embers:
            ember.y -= ember.speed * dt
            ember.x += math.sin(elapsed * 0.7 + ember.phase) * 10 * dt
            if ember.y < 140:
                ember.y = HEIGHT + random.uniform(0, 150)
                ember.x = random.uniform(180, WIDTH - 180)

    def draw(self, target: pygame.Surface, elapsed: float, foreground: bool) -> None:
        for flake in self.snow:
            if (flake.depth > 0.68) != foreground:
                continue
            fade = 115 + int(flake.depth * 100)
            color = (fade - 8, fade, min(255, fade + 20))
            pygame.draw.circle(target, color, (round(flake.x), round(flake.y)), flake.size)
            if flake.depth > 0.85 and flake.size > 1:
                pygame.draw.line(
                    target,
                    (color[0], color[1], color[2], 90),
                    (round(flake.x - 3), round(flake.y)),
                    (round(flake.x + 3), round(flake.y + 1)),
                    1,
                )
        if foreground:
            for ember in self.embers:
                shimmer = (math.sin(elapsed * 1.7 + ember.phase) + 1) * 0.5
                if shimmer > 0.35:
                    alpha = int(90 + shimmer * 130)
                    tint = (255, int(35 + shimmer * 45), int(75 + shimmer * 35))
                    pygame.draw.circle(
                        target, tint, (round(ember.x), round(ember.y)), ember.size
                    )
                    if ember.size > 1:
                        place_glow(target, ember.x, ember.y, 5, tint, alpha // 2)


class Kagune:
    """A small family of breathing, branching crimson tendrils."""

    def __init__(self) -> None:
        self.forms = [
            ((730, 810), (520, 670), (790, 445), (710, 235), 0.3),
            ((790, 850), (620, 735), (590, 530), (535, 385), 1.5),
            ((835, 835), (735, 690), (845, 555), (800, 390), 2.4),
            ((1190, 805), (1400, 690), (1125, 445), (1210, 230), 0.9),
            ((1130, 850), (1310, 725), (1355, 535), (1390, 370), 2.0),
            ((1085, 830), (1195, 680), (1100, 570), (1150, 420), 3.2),
        ]

    @staticmethod
    def _bezier(points: tuple[tuple[float, float], ...], t: float) -> tuple[float, float]:
        one = 1 - t
        x = one**3 * points[0][0] + 3 * one**2 * t * points[1][0]
        x += 3 * one * t**2 * points[2][0] + t**3 * points[3][0]
        y = one**3 * points[0][1] + 3 * one**2 * t * points[1][1]
        y += 3 * one * t**2 * points[2][1] + t**3 * points[3][1]
        return x, y

    def draw(self, target: pygame.Surface, elapsed: float) -> None:
        for form_index, (control, c1, c2, tip, phase) in enumerate(self.forms):
            curve: list[tuple[int, int]] = []
            for step in range(35):
                p = step / 34
                x, y = self._bezier((control, c1, c2, tip), p)
                curl = math.sin(elapsed * 1.15 + p * 5 + phase) * (8 + 14 * p)
                x += curl + math.sin(elapsed * 0.63 + phase) * 4
                y += math.sin(elapsed * 0.9 + phase + p * 4) * 4 * p
                curve.append((round(x), round(y)))

            pygame.draw.lines(target, (35, 5, 17), False, curve, 23)
            pygame.draw.lines(target, (94, 8, 29), False, curve, 13)
            pygame.draw.lines(target, (178, 15, 44), False, curve, 5)
            pygame.draw.lines(target, (255, 54, 80), False, curve, 2)

            for branch_number, p in enumerate((0.3, 0.52, 0.7)):
                index = int(p * (len(curve) - 1))
                origin = curve[index]
                direction = -1 if form_index < 3 else 1
                twig: list[tuple[int, int]] = [origin]
                for step in range(1, 9):
                    q = step / 8
                    twig.append(
                        (
                            round(origin[0] + direction * (q * (24 + branch_number * 5))
                                  + math.sin(elapsed + phase + q * 2) * q * 5),
                            round(origin[1] - q * (39 + branch_number * 4)),
                        )
                    )
                pygame.draw.lines(target, (101, 9, 29), False, twig, 6)
                pygame.draw.lines(target, (216, 22, 53), False, twig, 2)

            pulse = (elapsed * 0.24 + phase / math.tau) % 1
            pulse_index = min(len(curve) - 1, int(pulse * (len(curve) - 1)))
            px, py = curve[pulse_index]
            place_glow(target, px, py, 18, (255, 14, 48), 95)


class ChristmasTree:
    """Layered tree with independently swaying boughs and swinging ornaments."""

    def __init__(self) -> None:
        self.cx = WIDTH * 0.5
        self.top = 150
        self.rows: list[tuple[float, float, float]] = []
        for tier in range(11):
            p = tier / 10
            self.rows.append((250 + p * 575, 42 + p * 340, p))
        rng = random.Random(1225)
        self.ornaments: list[tuple[int, int, float, float, tuple[int, int, int]]] = []
        colors = ((220, 22, 54), (205, 211, 225), (143, 13, 39), (185, 140, 81))
        for index in range(56):
            row = min(9, int(index / 56 * 10 + rng.random() * 2))
            side = rng.choice((-1, 1))
            along = rng.uniform(0.38, 0.96)
            self.ornaments.append((row, side, along, rng.uniform(0, math.tau),
                                   colors[index % len(colors)]))

    def _sway(self, tier: int, side: int, elapsed: float, reach: float = 1.0) -> float:
        return math.sin(elapsed * 0.88 + tier * 0.57 + side * 0.8) * (3 + tier * 0.65) * reach

    def draw(self, target: pygame.Surface, elapsed: float) -> None:
        cx = self.cx + math.sin(elapsed * 0.47) * 4
        breathing = 0.97 + 0.03 * math.sin(elapsed * 0.62)
        place_glow(target, cx, 570, 275, (86, 5, 31), 58)
        place_glow(target, cx, 560, 175, (10, 67, 45), 25)

        # Trunk and the shadowed silhouette beneath the individual branches.
        pygame.draw.polygon(target, (29, 17, 22), ((cx - 29, 770), (cx + 29, 770),
                                                   (cx + 51, 935), (cx - 51, 935)))
        for tier, (y, width, p) in enumerate(self.rows):
            half_width = width * breathing
            sway = self._sway(tier, 1, elapsed)
            left = cx - half_width + self._sway(tier, -1, elapsed)
            right = cx + half_width + sway
            silhouette = [
                (round(cx), round(y - 30)),
                (round(left), round(y + 94)),
                (round(cx - half_width * 0.69), round(y + 78)),
                (round(cx - half_width * 0.46), round(y + 126)),
                (round(cx), round(y + 102)),
                (round(cx + half_width * 0.46), round(y + 126)),
                (round(cx + half_width * 0.69), round(y + 78)),
                (round(right), round(y + 94)),
            ]
            pygame.draw.polygon(target, (5, 23 + int(p * 8), 23 + int(p * 7)), silhouette)
            pygame.draw.lines(target, (17, 64, 51), True, silhouette, 2)

            for side in (-1, 1):
                self._draw_bough(target, cx, y + 34, half_width * 0.83, tier, side, elapsed)

        # Silver-red garland winds around the living canopy.
        garland_points: list[tuple[int, int]] = []
        for step in range(200):
            p = step / 199
            y = 225 + p * 655
            radius = (34 + p * 365) * breathing
            angle = p * math.tau * 5.3 + elapsed * 0.22
            side_position = math.sin(angle)
            local_tier = min(10, int(p * 10))
            sway = self._sway(local_tier, 1 if side_position >= 0 else -1, elapsed,
                              abs(side_position))
            x = cx + side_position * radius + sway
            garland_points.append((round(x), round(y + math.sin(angle * 2) * 3)))
        pygame.draw.lines(target, (52, 30, 43), False, garland_points, 7)
        pygame.draw.lines(target, (173, 45, 70), False, garland_points, 2)
        for step in range(0, len(garland_points), 6):
            x, y = garland_points[step]
            pulse = 0.55 + 0.45 * math.sin(elapsed * 2.3 - step * 0.13)
            colors = ((255, 38, 65), (236, 206, 155), (176, 139, 218))
            color = colors[(step // 6) % len(colors)]
            place_glow(target, x, y, 10, color, int(58 + pulse * 48))
            pygame.draw.circle(target, color, (x, y), 2 + int(pulse * 1.5))

        self._draw_branch_energy(target, cx, elapsed)
        self._draw_ornaments(target, cx, elapsed)
        self._draw_mask(target, cx + math.sin(elapsed * 0.45) * 2, 555, elapsed)
        self._draw_star(target, cx, self.top + math.sin(elapsed * 1.1) * 3, elapsed)

    def _draw_bough(
        self,
        target: pygame.Surface,
        cx: float,
        y: float,
        length: float,
        tier: int,
        side: int,
        elapsed: float,
    ) -> None:
        sway = self._sway(tier, side, elapsed)
        amp = length * 0.17
        x = lambda fraction: round(cx + side * length * fraction + sway * fraction)
        base_y = round(y + tier * 1.4)
        outline = [
            (round(cx), base_y),
            (x(0.18), base_y - 9 - amp * 0.08),
            (x(0.43), base_y - 21 - amp * 0.13),
            (x(0.7), base_y - 30 - amp * 0.11),
            (x(0.96), base_y - 43 - amp * 0.07),
            (x(0.81), base_y - 15),
            (x(0.68), base_y - 4),
            (x(0.51), base_y + 6),
            (x(0.34), base_y + 14),
            (x(0.18), base_y + 16),
        ]
        shadow = [(px + 3, py + 7) for px, py in outline]
        pygame.draw.polygon(target, (4, 17, 18), shadow)
        green = (8 + tier % 3, 43 + tier * 2, 31 + tier)
        pygame.draw.polygon(target, green, outline)
        edge = (20 + tier, 79 + tier * 2, 51 + tier)
        pygame.draw.lines(target, edge, False, outline[1:5], 3)

        # Fine needles make each moving bough read as a cluster of branches.
        for needle in range(1, 9):
            fraction = needle / 9
            root_x = x(fraction * 0.86)
            root_y = base_y - 28 * fraction
            reach = 20 + 10 * math.sin(fraction * math.pi) + tier * 0.7
            tip_x = round(root_x + side * reach)
            for twig in (-1, 1):
                tip_y = round(root_y + twig * (7 + fraction * 10))
                pygame.draw.line(
                    target, (17 + tier, 82 + tier * 2, 52 + tier),
                    (root_x, round(root_y + 5)), (tip_x, tip_y), 2,
                )
        pygame.draw.line(target, (92, 54, 49), (round(cx), base_y + 2),
                         (x(0.55), base_y - 12), 2)

    def _draw_branch_energy(self, target: pygame.Surface, cx: float, elapsed: float) -> None:
        for tier, (y, width, _) in enumerate(self.rows):
            for side in (-1, 1):
                phase = (elapsed * 0.3 + tier * 0.19 + side * 0.31) % 1
                x = cx + side * width * 0.72 * phase
                sy = y + 35 - math.sin(phase * math.pi / 2) * 22
                sway = self._sway(tier, side, elapsed, phase)
                place_glow(target, x + sway, sy, 12, (242, 12, 45), 90)
                pygame.draw.circle(target, (255, 47, 70), (round(x + sway), round(sy)), 2)

    def _draw_ornaments(self, target: pygame.Surface, cx: float, elapsed: float) -> None:
        for index, (tier, side, along, phase, color) in enumerate(self.ornaments):
            y, width, _ = self.rows[tier]
            anchor_x = cx + side * width * along + self._sway(tier, side, elapsed, along)
            anchor_y = y + 37 + along * 26
            swing = math.sin(elapsed * (1.55 + index % 4 * 0.08) + phase) * (3 + along * 5)
            length = 11 + (index % 3) * 3
            ball_x = anchor_x + swing
            ball_y = anchor_y + length
            pygame.draw.line(target, (155, 126, 117), (round(anchor_x), round(anchor_y)),
                             (round(ball_x), round(ball_y)), 1)
            place_glow(target, ball_x, ball_y, 11, color, 73)
            radius = 4 + index % 3
            pygame.draw.circle(target, color, (round(ball_x), round(ball_y)), radius)
            pygame.draw.circle(target, (247, 235, 222),
                               (round(ball_x - radius * 0.35), round(ball_y - radius * 0.35)),
                               max(1, radius // 3))

    def _draw_mask(self, target: pygame.Surface, cx: float, cy: float, elapsed: float) -> None:
        place_glow(target, cx, cy, 73, (240, 8, 39), 74)
        mask = [
            (cx - 55, cy - 44), (cx - 31, cy - 60), (cx + 31, cy - 60),
            (cx + 55, cy - 43), (cx + 64, cy + 14), (cx + 35, cy + 57),
            (cx, cy + 74), (cx - 35, cy + 57), (cx - 64, cy + 14),
        ]
        pygame.draw.polygon(target, (174, 170, 170), mask)
        pygame.draw.polygon(target, (37, 12, 23), mask, 5)
        pygame.draw.line(target, (75, 20, 32), (cx, cy - 51), (cx, cy + 60), 3)
        pygame.draw.arc(target, (67, 16, 29), (cx - 39, cy + 6, 78, 40), math.pi, math.tau, 3)
        pulse = 0.8 + 0.2 * math.sin(elapsed * 2.5)
        for side in (-1, 1):
            eye_x = cx + side * 29
            eye_y = cy - 15
            pygame.draw.ellipse(target, (28, 4, 14), (eye_x - 17, eye_y - 9, 34, 20))
            place_glow(target, eye_x, eye_y, 20, (255, 7, 37), int(120 * pulse))
            pygame.draw.ellipse(target, (243, 14, 44), (eye_x - 11, eye_y - 5, 22, 11))
            pygame.draw.circle(target, (255, 225, 223), (round(eye_x), round(eye_y)), 2)

    def _draw_star(self, target: pygame.Surface, cx: float, cy: float, elapsed: float) -> None:
        rotation = math.sin(elapsed * 0.37) * 0.055
        place_glow(target, cx, cy, 70, (255, 189, 100), 108)
        points = []
        for index in range(10):
            angle = -math.pi / 2 + index * math.pi / 5 + rotation
            radius = 38 if index % 2 == 0 else 17
            points.append((cx + math.cos(angle) * radius, cy + math.sin(angle) * radius))
        pygame.draw.polygon(target, (243, 198, 117), points)
        pygame.draw.polygon(target, (255, 242, 206), points, 2)
        pygame.draw.circle(target, (255, 247, 217), (round(cx), round(cy)), 5)
        for ray in range(4):
            angle = elapsed * 0.12 + ray * math.pi / 2
            x1, y1 = cx + math.cos(angle) * 46, cy + math.sin(angle) * 46
            x2, y2 = cx + math.cos(angle) * 60, cy + math.sin(angle) * 60
            pygame.draw.line(target, (255, 225, 172), (round(x1), round(y1)),
                             (round(x2), round(y2)), 2)


class TokyoNight:
    """Owns the scene surfaces, atmospheric city, and cinematic title card."""

    def __init__(self) -> None:
        self.background = pygame.Surface((WIDTH, HEIGHT))
        self.fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self._build_background()
        self._build_fog()
        self.kagune = Kagune()
        self.tree = ChristmasTree()
        self.weather = Weather()
        self.title_font = pygame.font.SysFont("serif", 48, bold=True)
        self.subtitle_font = pygame.font.SysFont("serif", 18)
        self.label_font = pygame.font.SysFont("sans", 17, bold=True)
        self.title = self.title_font.render("A CHRISTMAS NIGHT IN TOKYO", True, PALE)
        self.subtitle = self.subtitle_font.render(
            "WARD 20   /   THE ONE-EYED KING   /   DECEMBER 24", True, (181, 73, 99)
        )
        self.label = self.label_font.render("東京  //  WARD 20", True, (211, 180, 191))

    def _build_background(self) -> None:
        for y in range(HEIGHT):
            p = y / HEIGHT
            color = (int(7 + 7 * p), int(8 + 4 * p), int(18 + 10 * p))
            pygame.draw.line(self.background, color, (0, y), (WIDTH, y))

        rng = random.Random(20061224)
        # Distant skyline, varied rooflines, lit windows, signs and overhead cables.
        for layer, base_y in ((0, 760), (1, 820)):
            count = 35 if layer == 0 else 24
            step = WIDTH // count
            for index in range(count):
                x = index * step - 12
                building_width = rng.randint(step - 16, step + 24)
                building_height = rng.randint(140, 390) if layer == 0 else rng.randint(100, 285)
                roof = base_y - building_height
                shade = rng.randint(9, 19) if layer == 0 else rng.randint(8, 15)
                building_color = (shade, shade, shade + 10)
                pygame.draw.rect(self.background, building_color,
                                 (x, roof, building_width, HEIGHT - roof))
                pygame.draw.line(self.background, (25, 23, 36), (x, roof), (x + building_width, roof), 2)
                if rng.random() < 0.25:
                    sign = pygame.Rect(x + 7, roof + 35, 8, rng.randint(35, 100))
                    pygame.draw.rect(self.background, (50, 12, 32), sign)
                    pygame.draw.line(self.background, (130, 23, 50),
                                     (sign.centerx, sign.top + 5), (sign.centerx, sign.bottom - 5), 2)
                for wy in range(roof + 16, HEIGHT - 160, 24):
                    for wx in range(x + 11, x + building_width - 8, 19):
                        if rng.random() > (0.90 if layer == 0 else 0.84):
                            window = rng.choice(((108, 40, 54), (108, 83, 73), (44, 66, 78)))
                            pygame.draw.rect(self.background, window, (wx, wy, 6, 10))

        # Crimson winter moon and restrained halo.
        place_glow(self.background, 1500, 217, 134, (159, 10, 42), 43)
        pygame.draw.circle(self.background, (91, 15, 37), (1500, 217), 69)
        pygame.draw.circle(self.background, (118, 20, 43), (1477, 195), 11)
        pygame.draw.circle(self.background, (66, 10, 31), (1524, 244), 18)

        for points in (
            ((0, 188), (282, 191), (525, 183)),
            ((1920, 288), (1650, 278), (1470, 284)),
            ((330, 182), (338, 365)),
            ((1695, 278), (1695, 427)),
        ):
            pygame.draw.lines(self.background, (24, 21, 33), False, points, 2)

        # Wet street plane, curb, and perspective reflections.
        pygame.draw.rect(self.background, (9, 10, 18), (0, 882, WIDTH, 198))
        pygame.draw.line(self.background, (77, 26, 47), (0, 883), (WIDTH, 883), 2)
        for i in range(22):
            x = i * 104 + rng.randint(-20, 20)
            width = rng.randint(24, 135)
            color = rng.choice(((50, 17, 34), (34, 27, 45), (67, 21, 39)))
            pygame.draw.line(self.background, color, (x, 895), (x + width, 1070), rng.randint(1, 3))
        for y in range(910, 1070, 42):
            pygame.draw.line(self.background, (20, 18, 29), (0, y), (WIDTH, y), 1)

    def _build_fog(self) -> None:
        rng = random.Random(47)
        for _ in range(60):
            x = rng.randrange(-100, WIDTH + 100)
            y = rng.randrange(615, 975)
            rx = rng.randrange(45, 190)
            ry = rng.randrange(8, 31)
            alpha = rng.randrange(2, 8)
            color = rng.choice(((128, 132, 162), (125, 68, 96), (87, 100, 133)))
            pygame.draw.ellipse(self.fog, (*color, alpha), (x - rx, y - ry, rx * 2, ry * 2))

    def update(self, dt: float, elapsed: float) -> None:
        self.weather.update(dt, elapsed)

    def draw(self, target: pygame.Surface, elapsed: float) -> None:
        target.blit(self.background, (0, 0))
        fog_shift = math.sin(elapsed * 0.12) * 22
        target.blit(self.fog, (round(fog_shift), 0))
        target.blit(self.fog, (round(fog_shift - WIDTH), 0))
        self.kagune.draw(target, elapsed)
        self.weather.draw(target, elapsed, foreground=False)
        self.tree.draw(target, elapsed)
        self.weather.draw(target, elapsed, foreground=True)

        target.blit(self.label, (72, 62))
        pygame.draw.line(target, (153, 43, 69), (72, 94), (220, 94), 2)
        title_rect = self.title.get_rect(center=(WIDTH // 2, 1000))
        place_glow(target, WIDTH // 2, 1002, 195, (100, 7, 30), 31)
        target.blit(self.title, title_rect)
        subtitle_rect = self.subtitle.get_rect(center=(WIDTH // 2, 1045))
        target.blit(self.subtitle, subtitle_rect)


class GhoulmasApp:
    """Window and timing controller; all scene drawing uses a 1920x1080 canvas."""

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("TOKYO GHOUL // CHRISTMAS NIGHT")
        self.window = pygame.display.set_mode((1280, 720), pygame.RESIZABLE)
        self.canvas = pygame.Surface((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.scene = TokyoNight()
        self.running = True
        self.fullscreen = False
        self.elapsed = 0.0

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_f:
                    self.fullscreen = not self.fullscreen
                    if self.fullscreen:
                        self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        self.window = pygame.display.set_mode((1280, 720), pygame.RESIZABLE)
            elif event.type == pygame.VIDEORESIZE and not self.fullscreen:
                self.window = pygame.display.set_mode(event.size, pygame.RESIZABLE)

    def _present(self) -> None:
        window_width, window_height = self.window.get_size()
        scale = min(window_width / WIDTH, window_height / HEIGHT)
        render_size = (max(1, round(WIDTH * scale)), max(1, round(HEIGHT * scale)))
        frame = pygame.transform.smoothscale(self.canvas, render_size)
        self.window.fill((0, 0, 0))
        self.window.blit(frame, ((window_width - render_size[0]) // 2,
                                 (window_height - render_size[1]) // 2))
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self.elapsed += dt
            self._handle_events()
            self.scene.update(dt, self.elapsed)
            self.scene.draw(self.canvas, self.elapsed)
            self._present()
        pygame.quit()


def main() -> None:
    try:
        GhoulmasApp().run()
    except pygame.error as error:
        pygame.quit()
        print(f"Unable to start the Tokyo Ghoul Christmas window: {error}", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
