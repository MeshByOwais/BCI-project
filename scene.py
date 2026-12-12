import random
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import pygame


@dataclass
class Camera:
    x: float = 0.0
    y: float = 0.0

    def follow(self, player_center, screen_size):
        x, y = player_center
        half_width, half_height = (size / 2 for size in screen_size)
        center_x = self.x + half_width
        center_y = self.y + half_height

        # The camera only moves when the player leaves the middle of the screen
        if x > center_x + 60:
            self.x = x - 60 - half_width
        elif x < center_x - 60:
            self.x = x + 60 - half_width

        if y > center_y + 90:
            self.y = y - 90 - half_height
        elif y < center_y - 90:
            self.y = y + 90 - half_height

    def screen_rect(self, x, y, width, height):
        return pygame.Rect(x - self.x, y - self.y, width, height)


@cache
def load_buildings():
    folder = Path(__file__).with_name("assets")
    buildings = []
    for filename in (
        "karachi-apartment-study.png",
        "karachi-apartment-wide.png",
        "karachi-mosque.png",
    ):
        image = pygame.image.load(folder / filename)
        image = image.subsurface(image.get_bounding_rect())
        width, height = image.get_size()
        buildings.append(pygame.transform.scale(image, (width * 2, height * 2)))
    return tuple(buildings)


def draw_skyline(screen, camera, sky_seed):
    screen.fill((42, 52, 78))
    street_y = int(400 - camera.y)
    screen.fill((28, 35, 54), (0, max(0, street_y), screen.get_width(), screen.get_height()))

    bg_x = int(camera.x // 4)
    buildings = load_buildings()
    chunk_width = sum(image.get_width() for image in buildings) + 80
    first_chunk = bg_x // chunk_width
    last_chunk = (bg_x + screen.get_width() - 1) // chunk_width

    for chunk in range(first_chunk, last_chunk + 1):
        rng = random.Random(sky_seed + chunk * 7919)
        row = list(buildings)
        rng.shuffle(row)
        x = chunk * chunk_width + rng.randint(12, 24) - bg_x
        for image in row:
            screen.blit(image, (x, street_y - image.get_height()))
            x += image.get_width() + rng.randint(12, 24)


def draw_ground(screen, camera, platforms, decorations):
    for tile, color in decorations:
        pygame.draw.rect(screen, color, camera.screen_rect(*tile))
    for tile in platforms:
        pygame.draw.rect(screen, (76, 204, 127), camera.screen_rect(*tile))


def draw_key(screen, camera, key):
    x, y = camera.screen_rect(*key).topleft
    gold = (235, 191, 92)
    pygame.draw.rect(screen, gold, (x, y, 8, 8), 2)
    pygame.draw.rect(screen, gold, (x + 7, y + 3, 11, 2))
    pygame.draw.rect(screen, gold, (x + 14, y + 5, 2, 4))


def draw_characters(screen, camera, player, npcs, hero_frame):
    for npc in npcs:
        pygame.draw.rect(screen, npc.color, camera.screen_rect(*npc.rect))
    # Line up the art with the feet of the collision box.
    feet = (player.center[0] - camera.x, player.y + player.h - camera.y)
    screen.blit(hero_frame, hero_frame.get_rect(midbottom=feet))
