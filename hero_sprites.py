from pathlib import Path

import pygame

from spritesheet import load_spritesheet


HERO_ASSETS = Path(__file__).resolve().parent / "assets" / "hero"
RUN_FRAMES = tuple(f"run_{number}" for number in range(1, 11))
RUN_CELL_WIDTH = 2816 / len(RUN_FRAMES)
JUMP_FRAMES = ("jump_1", "jump_2", "jump_3")

# Each box is left top width height in the original PNG.
FRAME_BOXES = {
    "idle": {"idle": (477, 432, 180, 288)},
    "run": {
        name: (round((column + 0.5) * RUN_CELL_WIDTH) - 50, 99, 100, 78)
        for column, name in enumerate(RUN_FRAMES)
    },
    "jump": {
        name: (205 + column * 576, 176, 136, 184)
        for column, name in enumerate(JUMP_FRAMES)
    },
    # The first four cells in this sheet are empty
    "extra": {"extra_1": (1807, 140, 109, 112), "extra_2": (2223, 140, 109, 112)},
}
DRAW_HEIGHTS = {"idle": 48, "run": 52, "jump": 62, "extra": 62}


def load_hero_frames():
    frames = {}
    for sheet, boxes in FRAME_BOXES.items():
        crops = load_spritesheet(HERO_ASSETS / f"{sheet}.png", boxes)
        for name, crop in crops.items():
            height = DRAW_HEIGHTS[sheet]
            width = round(crop.get_width() * height / crop.get_height())
            frames[name] = pygame.transform.scale(crop, (width, height))
    return frames


class HeroAnimation:
    def __init__(self):
        self.right_frames = load_hero_frames()
        self.left_frames = {
            name: pygame.transform.flip(frame, True, False)
            for name, frame in self.right_frames.items()
        }
        self.facing_right = True
        self.motion = "idle"
        self.elapsed = 0.0

    def frame(self, dt, dx, on_ground):
        if dx:
            self.facing_right = dx > 0

        if not on_ground:
            motion = "jump"
        elif dx:
            motion = "run"
        else:
            motion = "idle"

        if motion == self.motion:
            self.elapsed += dt
        else:
            self.motion = motion
            self.elapsed = 0.0

        # Wrap the run cycle then hold the last jump pose until landing
        if motion == "run":
            name = RUN_FRAMES[int(self.elapsed * 14) % len(RUN_FRAMES)]
        elif motion == "jump":
            name = JUMP_FRAMES[min(int(self.elapsed * 9), len(JUMP_FRAMES) - 1)]
        else:
            name = "idle"

        frames = self.right_frames if self.facing_right else self.left_frames
        return frames[name]
