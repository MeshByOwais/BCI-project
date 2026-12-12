import random

import pygame


RAIN_COUNT = 140
RAIN_WIND = -65.0
SPLASH_GRAVITY = 520.0
MAX_SPLASHES = 260


class Particles:
    def __init__(self, screen_size, camera):
        self.dust = []
        self.splashes = []
        self.rain = [
            self.make_raindrop(screen_size, camera, random_y=True) for _ in range(RAIN_COUNT)
        ]

    def spawn_dust(self, x, y, direction):
        for _ in range(random.randint(2, 4)):
            self.dust.append({
                "x": x,
                "y": y,
                "vx": random.uniform(-40, 40) - direction * 40,
                "vy": random.uniform(-30, -5),
                "life": 0.4,
                "max_life": 0.4,
                "radius": random.randint(2, 4),
            })

    def update_dust(self, dt):
        alive = []
        for particle in self.dust:
            particle["life"] -= dt
            if particle["life"] > 0:
                particle["x"] += particle["vx"] * dt
                particle["y"] += particle["vy"] * dt
                alive.append(particle)
        self.dust = alive

    @staticmethod
    def make_raindrop(screen_size, camera, random_y=False):
        width, height = screen_size
        depth = random.uniform(0.6, 1.0)
        return {
            "x": camera.x + random.uniform(-120.0, width + 120.0),
            "y": camera.y + (
                random.uniform(-height, height) if random_y else random.uniform(-80.0, -10.0)
            ),
            "vy": random.uniform(520.0, 760.0) * depth,
            "length": random.uniform(10.0, 18.0) * depth,
            "alpha": int(170 * depth),
            "can_splash": depth >= 0.9,
        }

    def spawn_splash(self, x, y):
        if len(self.splashes) >= MAX_SPLASHES:
            return

        count = min(random.randint(2, 4), MAX_SPLASHES - len(self.splashes))
        for _ in range(count):
            life = random.uniform(0.16, 0.28)
            self.splashes.append({
                "x": x,
                "y": y - 1.0,
                "vx": RAIN_WIND * 0.35 + random.uniform(-85.0, 85.0),
                "vy": random.uniform(-140.0, -55.0),
                "life": life,
                "max_life": life,
                "radius": random.choice([1, 2]),
            })

    @staticmethod
    def rain_hit_y(x, old_bottom, new_bottom, platforms):
        # A fast drop can cross more than one platform in one frame.
        return min(
            (tile.y for tile in platforms
             if tile.x <= x <= tile.right and old_bottom <= tile.y <= new_bottom),
            default=None,
        )

    def update_rain(self, dt, screen_size, camera, platforms):
        width, height = screen_size
        for drop in self.rain:
            old_bottom = drop["y"] + drop["length"]
            drop["x"] += RAIN_WIND * dt
            drop["y"] += drop["vy"] * dt
            new_bottom = drop["y"] + drop["length"]

            hit_y = self.rain_hit_y(drop["x"], old_bottom, new_bottom, platforms)
            screen_x = drop["x"] - camera.x
            if hit_y is not None and drop["can_splash"]:
                self.spawn_splash(drop["x"], hit_y)
                drop.update(self.make_raindrop(screen_size, camera))
            elif drop["y"] > height or screen_x < -160 or screen_x > width + 160:
                if drop["y"] > height and drop["can_splash"]:
                    self.spawn_splash(drop["x"], float(height))
                drop.update(self.make_raindrop(screen_size, camera))

        alive = []
        for splash in self.splashes:
            splash["life"] -= dt
            if splash["life"] > 0:
                splash["vy"] += SPLASH_GRAVITY * dt
                splash["x"] += splash["vx"] * dt
                splash["y"] += splash["vy"] * dt
                alive.append(splash)
        self.splashes = alive

    def draw_dust(self, screen, camera):
        for particle in self.dust:
            radius = particle["radius"]
            # aka alpha does what alpha wants
            alpha = max(0, min(255, int(200 * (particle["life"] / particle["max_life"]))))
            dot = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(dot, (170, 160, 140, alpha), (radius, radius), radius)
            screen.blit(dot, (particle["x"] - camera.x - radius, particle["y"] - camera.y - radius))

    def draw_rain(self, screen, camera):
        layer = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        slope = RAIN_WIND / 640.0
        for drop in self.rain:
            x = drop["x"] - camera.x
            y = drop["y"] - camera.y
            length = drop["length"]
            pygame.draw.line(layer, (180, 210, 245, drop["alpha"]),
                             (x, y), (x + length * slope, y + length), 1)

        for splash in self.splashes:
            alpha = max(0, min(220, int(220 * (splash["life"] / splash["max_life"]))))
            center = (int(splash["x"] - camera.x), int(splash["y"] - camera.y))
            pygame.draw.circle(layer, (195, 225, 255, alpha), center, splash["radius"])

        screen.blit(layer, (0, 0))
