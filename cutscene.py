from pathlib import Path

import pygame

from dialogue import make_bubble


# put the lines in the order they play
CALL_LINES = (
    ("ring", 0.9),
    ("mom", ("Come back home. You said you'd be back by now.",)),
    ("hero", ("I know, Mom. I want to stay", "in Pakistan a little longer.")),
    ("pause", 0.65),
    ("mom", ("You said this was just a visit.",)),
    ("hero", ("It was. Then I felt at home here too.", "Can we talk tomorrow?")),
    ("mom", ("Fine. But call me this time. Are you coming home soon?",)),
    ("hero", ("No, Mom. I don't think", "I'm gonna leave Pakistan.",
              "I love it too much.")),
)


class PhoneCall:
    def __init__(self, font):
        self.line_index = -1
        self.wait = 0.0
        self.lines = []
        white = (255, 255, 255)
        for speaker, words in CALL_LINES:
            if speaker == "mom":
                text = font.render("Mom: " + words[0], False, white)
            elif speaker == "hero":
                text = make_bubble(font, words)
            else:
                text = words
            self.lines.append((speaker, text))

        self.hint = font.render("Press E to continue", False, white)
        self.rain = None
        self.ring = None
        self.rain_volume = 0.25
        if pygame.mixer.get_init():
            folder = Path(__file__).with_name("assets") / "sounds"
            self.rain = pygame.mixer.Sound(folder / "rain.ogg")
            self.ring = pygame.mixer.Sound(folder / "phone-ring.ogg")
            self.rain.set_volume(self.rain_volume)
            self.ring.set_volume(0.45)
            self.rain.play(loops=-1)

    @property
    def active(self):
        return 0 <= self.line_index < len(self.lines)

    def start(self):
        if self.line_index == -1:
            self.next_line()
            if self.ring is not None:
                self.ring.play()

    def advance(self):
        if self.active and not self.wait:
            self.next_line()

    def next_line(self):
        self.line_index += 1
        if self.active:
            speaker, text = self.lines[self.line_index]
            if speaker in ("ring", "pause"):
                self.wait = text

    def update(self, dt):
        if self.wait:
            self.wait = max(0.0, self.wait - dt)
            if not self.wait:
                self.next_line()

        if self.rain is not None:
            # turn the rain down during the call
            target = 0.07 if self.active else 0.25
            step = dt * 0.55
            self.rain_volume += max(-step, min(step, target - self.rain_volume))
            self.rain.set_volume(self.rain_volume)

    def draw(self, screen, player, camera):
        middle = screen.get_width() // 2
        speaker, text = self.lines[self.line_index]
        if speaker == "mom":
            screen.blit(text, text.get_rect(midtop=(middle, 20)))
        elif speaker == "hero":
            anchor = (player.center[0] - camera.x, player.y - camera.y - 8)
            place = text.get_rect(midbottom=anchor)
            # keep the bubble on screen
            place.clamp_ip(screen.get_rect().inflate(-16, -16))
            screen.blit(text, place)
        else:
            return

        screen.blit(self.hint, self.hint.get_rect(midtop=(middle, 44)))
