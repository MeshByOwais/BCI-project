import pygame

from level import TILE_SIZE


# row and first column and number of tiles
LEDGE_TILES = ((4, 22, 3), (2, 36, 4))
CRUMBLE_TIME = 0.28
RETURN_TIME = 2.5
FALL_GRAVITY = 2250.0


class CrumblingLedge:
    def __init__(self, tiles):
        self.tiles = tiles
        self.rect = tiles[0].unionall(tiles[1:])
        self.timer = 0.0
        self.broken = False
        self.fall_speed = 0.0
        self.fall_y = 0.0

    def update(self, dt, player):
        if self.broken:
            self.timer = max(0.0, self.timer - dt)
            self.fall_speed += FALL_GRAVITY * dt
            self.fall_y += self.fall_speed * dt
            # wait if the player is in the way
            if self.timer == 0 and not player.overlaps(self.rect):
                self.broken = False
        elif self.timer > 0:
            self.timer -= dt
            if self.timer <= 0:
                self.broken = True
                self.timer = RETURN_TIME
                self.fall_speed = 0.0
                self.fall_y = 0.0
                return True
        elif (
            player.on_ground
            and player.y + player.h == self.rect.top
            and player.x < self.rect.right
            and player.x + player.w > self.rect.left
        ):
            self.timer = CRUMBLE_TIME

        return False

    def draw(self, screen, camera):
        shake = 0
        drop = 0
        if self.broken:
            drop = int(self.fall_y // 2) * 2
        elif self.timer > 0:
            shake = 2 * (int(self.timer * 60) % 3 - 1)

        for tile in self.tiles:
            rect = camera.screen_rect(*tile).move(shake, drop)
            pygame.draw.rect(screen, (76, 204, 127), rect)


def load_crumbling_ledges(platforms):
    ledges = []
    for row, column, count in LEDGE_TILES:
        tiles = [tile for tile in platforms if tile.y == row * TILE_SIZE
                 and column * TILE_SIZE <= tile.x < (column + count) * TILE_SIZE]
        if tiles:
            ledges.append(CrumblingLedge(tiles))
    return ledges
