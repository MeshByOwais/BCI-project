from dataclasses import dataclass

import pygame


SPAWN = (50.0, 50.0)
COYOTE_TIME = 0.1
JUMP_BUFFER_TIME = 0.1


@dataclass
class Player:
    x: float = SPAWN[0]
    y: float = SPAWN[1]
    w: int = 40
    h: int = 40
    speed: float = 300.0
    vy: float = 0.0
    gravity: float = 1800.0
    jump_force: float = -800.0
    on_ground: bool = False
    coyote_timer: float = 0.0
    jump_buffer_timer: float = 0.0

    @property
    def center(self):
        return self.x + self.w / 2, self.y + self.h / 2

    def walk(self, keys, dt):
        dx = 0.0
        if keys[pygame.K_a]:
            dx -= self.speed * dt
        if keys[pygame.K_d]:
            dx += self.speed * dt
        self.x += dx
        return dx

    def overlaps(self, tile):
        # Keep the player position as a float until drawing
        return (
            self.x < tile.right
            and tile.x < self.x + self.w
            and self.y < tile.bottom
            and tile.y < self.y + self.h
        )

    def resolve_walls(self, dx, platforms):
        for tile in platforms:
            if self.x - 100 < tile.x < self.x + 100 and self.overlaps(tile):
                if dx > 0:
                    self.x = tile.x - self.w
                elif dx < 0:
                    self.x = tile.right

    def queue_jump(self):
        # Remember a press made just before landing
        self.jump_buffer_timer = JUMP_BUFFER_TIME

    def fall(self, dt, platforms):
        if self.jump_buffer_timer > 0 and self.coyote_timer > 0:
            self.vy = self.jump_force
            self.on_ground = False
            self.coyote_timer = 0.0
            self.jump_buffer_timer = 0.0

        self.vy += self.gravity * dt
        dy = self.vy * dt
        self.y += dy
        was_on_ground = self.on_ground
        self.on_ground = False

        # Check floors and ceilings after resolving walls.
        for tile in platforms:
            if self.overlaps(tile):
                if dy > 0:
                    self.y = tile.y - self.h
                    self.vy = 0.0
                    self.on_ground = True
                elif dy < 0:
                    self.y = tile.bottom
                    self.vy = 0.0

        # The player gets a brief grace period after walking off a ledge
        if self.on_ground:
            self.coyote_timer = COYOTE_TIME
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)
        return self.on_ground and not was_on_ground

    def respawn_if_below(self, screen_height):
        if self.y > screen_height:
            self.x, self.y = SPAWN
            self.vy = 0.0
