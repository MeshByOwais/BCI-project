import random
from dataclasses import dataclass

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


def draw_skyline(screen, camera, sky_seed):
    screen.fill((42, 52, 78))
    screen_width, screen_height = screen.get_size()
    bg_x = int(camera.x // 4)
    first_chunk = (bg_x - 120) // 400
    last_chunk = (bg_x + screen_width - 1) // 400
    windows = pygame.Surface(screen.get_size(), pygame.SRCALPHA)

    for chunk in range(first_chunk, last_chunk + 1):
        # The same chunk should look the same if you turn around.
        rng = random.Random(sky_seed + chunk * 7919)
        for _ in range(4):
            x = chunk * 400 + rng.randrange(0, 341) - bg_x
            width = 56 + rng.randrange(0, 13) * 4
            height = 140 + rng.randrange(0, 46) * 4
            y = screen_height - height
            pygame.draw.rect(screen, (28, 35, 54), (x, y, width, height))

            for wy in range(y + 16, screen_height - 27, 24):
                for wx in range(x + 10, x + width - 17, 18):
                    if rng.random() > 0.35:
                        pygame.draw.rect(windows, (245, 214, 122, 178), (wx, wy, 8, 10))

    screen.blit(windows, (0, 0))


def draw_ground(screen, camera, platforms, decorations):
    for tile, color in decorations:
        pygame.draw.rect(screen, color, camera.screen_rect(*tile))
    for tile in platforms:
        pygame.draw.rect(screen, (76, 204, 127), camera.screen_rect(*tile))


def draw_characters(screen, camera, player, npcs, hero_frame):
    for npc in npcs:
        pygame.draw.rect(screen, npc.color, camera.screen_rect(*npc.rect))
    # Line up the art with the feet of the collision box.
    feet = (player.center[0] - camera.x, player.y + player.h - camera.y)
    screen.blit(hero_frame, hero_frame.get_rect(midbottom=feet))
