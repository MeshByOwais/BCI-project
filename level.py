import pygame

from dialogue import NPC_DEFINITIONS, create_npc


TILE_SIZE = 50
DECOR_COLORS = {"!": (30, 30, 30)}

# 1 is block ! is background scenery and A and B place the NPCs
LEVEL_MAP = (
    "........................................................................",
    "........................................................................",
    "....................................1111....11.................!........",
    ".............................111...................B..........!!!.......",
    "......................111........................11111.......!!!!!......",
    ".............11111............................................!!!.......",
    "..............................................................!!!.......",
    ".....A........................................................!!!.......",
    "11111111111111!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!111111111111111111",
    "111111111111111!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!1111111111111111111",
    "111111111111111111111111111111111111111111111111111111111111111111111111",
    "111111111111111111111111111111111111111111111111111111111111111111111111",
)


def load_level(font):
    platforms = []
    decorations = []
    npcs = []

    for row, tiles in enumerate(LEVEL_MAP):
        for column, marker in enumerate(tiles):
            tile = pygame.Rect(column * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            if marker == "1":
                platforms.append(tile)
            elif marker in DECOR_COLORS:
                decorations.append((tile, DECOR_COLORS[marker]))
            elif marker in NPC_DEFINITIONS:
                # Center the NPC in the tile and line up its feet with the bottom.
                rect = pygame.Rect(0, 0, 40, 40)
                rect.midbottom = tile.midbottom
                npcs.append(create_npc(font, NPC_DEFINITIONS[marker], rect))

    return platforms, decorations, npcs
