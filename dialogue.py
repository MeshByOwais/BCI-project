from dataclasses import dataclass

import pygame


NPC_DEFINITIONS = {
    "A": {
        "id": "old_man",
        "color": (189, 156, 230),
        "choices": ("Need something?", "X Find work", "Y Where am I?", "Z Leave"),
        "replies": {
            pygame.K_x: {
                "text": ("Find the lookout ahead.", "Come back later."),
                "start_quest": "reach_b",
            },
            pygame.K_y: {"text": ("You're on the old road.",)},
            pygame.K_z: {"text": ("Goodbye.",)},
        },
    },
    "B": {
        "id": "lookout",
        "color": (245, 185, 110),
        "choices": ("I lost my key.", "X I'll find it", "Y Where is it?", "Z Later"),
        "replies": {
            pygame.K_x: {
                "text": ("It's at the end of the obby.", "Bring it back to me, please."),
                "start_quest": "return_key",
            },
            pygame.K_y: {"text": ("Keep going right.", "It should be on the last tile.")},
            pygame.K_z: {"text": ("Safe travels.",)},
        },
    },
}


@dataclass
class NPC:
    npc_id: str
    rect: pygame.Rect
    color: tuple
    replies: dict
    choice_bubble: pygame.Surface
    reply_bubbles: dict
    dialogue: pygame.Surface | None = None


def make_bubble(font, lines):
    ink = (30, 24, 36)
    paper = (255, 249, 232)
    text = [font.render(line, False, ink) for line in lines]
    body = pygame.Rect(0, 0, max(line.get_width() for line in text) + 48, 24 + len(text) * 12)
    bubble = pygame.Surface((body.width, body.height + 8), pygame.SRCALPHA)
    x, y = body.midbottom

    pygame.draw.ellipse(bubble, ink, body)
    pygame.draw.polygon(bubble, ink, [(x - 15, y - 7), (x + 5, y - 7), (x, y + 7)])
    pygame.draw.polygon(bubble, paper, [(x - 10, y - 7), (x + 2, y - 7), (x, y + 3)])
    pygame.draw.ellipse(bubble, paper, body.inflate(-4, -4))

    for row, line in enumerate(text):
        bubble.blit(line, line.get_rect(center=(x, 18 + row * 12)))

    # Build it at half size so the edges stay blocky when scaled up
    return pygame.transform.scale(bubble, (bubble.get_width() * 2, bubble.get_height() * 2))


def create_npc(font, definition, rect):
    replies = definition["replies"]
    return NPC(
        npc_id=definition["id"],
        rect=rect,
        color=definition["color"],
        replies=replies,
        choice_bubble=make_bubble(font, definition["choices"]),
        reply_bubbles={key: make_bubble(font, reply["text"]) for key, reply in replies.items()},
    )


class Conversations:
    def __init__(self, npcs, font):
        self.npcs = npcs
        self.active = None
        self.quests = {
            "reach_b": {"title": "Find the Lookout", "state": "not_started"},
            "return_key": {"title": "Return the Key", "state": "not_started"},
        }
        self.key_returned = make_bubble(font, ("That's my key!", "Thanks for bringing it back."))
        self.prompt = font.render("E to talk", False, (255, 255, 255))

    @staticmethod
    def is_near(npc, player):
        x, y = player.center
        return abs(x - npc.rect.centerx) <= 90 and abs(y - npc.rect.centery) <= 65

    def nearest_npc(self, player):
        x, y = player.center
        nearby = (npc for npc in self.npcs if self.is_near(npc, player))
        return min(
            nearby,
            key=lambda npc: (npc.rect.centerx - x) ** 2 + (npc.rect.centery - y) ** 2,
            default=None,
        )

    def close_distant(self, player):
        for npc in self.npcs:
            if not self.is_near(npc, player):
                npc.dialogue = None
                if self.active is npc:
                    self.active = None

    def handle_key(self, key, player):
        npc = self.nearest_npc(player)
        if npc is None:
            self.active = None
        elif key == pygame.K_e:
            if self.active is npc and npc.dialogue is not None:
                npc.dialogue = None
                self.active = None
            else:
                for other in self.npcs:
                    other.dialogue = None
                npc.dialogue = npc.choice_bubble
                self.active = npc
                if npc.npc_id == "lookout":
                    self.talk_to_lookout(npc)
        elif self.active is npc and npc.dialogue is npc.choice_bubble and key in npc.reply_bubbles:
            npc.dialogue = npc.reply_bubbles[key]
            quest_id = npc.replies[key].get("start_quest")
            if quest_id and self.quests[quest_id]["state"] == "not_started":
                self.quests[quest_id]["state"] = "active"

    def talk_to_lookout(self, npc):
        if self.quests["reach_b"]["state"] == "active":
            self.quests["reach_b"]["state"] = "complete"

        quest = self.quests["return_key"]
        if quest["state"] == "carrying":
            quest["state"] = "complete"
        if quest["state"] == "complete":
            npc.dialogue = self.key_returned

    def draw(self, screen, player, camera):
        for npc in self.npcs:
            if self.is_near(npc, player):
                bubble = self.prompt if npc.dialogue is None else npc.dialogue
                anchor = (npc.rect.centerx - camera.x, npc.rect.y - camera.y - 6)
                screen.blit(bubble, bubble.get_rect(midbottom=anchor))
