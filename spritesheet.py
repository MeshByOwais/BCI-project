import pygame


def load_spritesheet(path, areas):
    sheet = pygame.image.load(path)
    return {name: sheet.subsurface(area).copy() for name, area in areas.items()}
