import random

import pygame

from crumbling import load_crumbling_ledges
from cutscene import PhoneCall
from dialogue import Conversations
from effects import Particles
from hero_sprites import HeroAnimation
from level import load_level
from player import Player
from scene import Camera, draw_characters, draw_ground, draw_key, draw_skyline


def play_round(screen, clock, font, phone_call):
    player = Player()
    hero = HeroAnimation()
    camera = Camera()
    platforms, decorations, npcs = load_level(font)
    # a step back up from the far bank
    platforms.append(pygame.Rect(2675, 300, 100, 50))
    crumbling_ledges = load_crumbling_ledges(platforms)
    crumble_tiles = {tile.topleft for ledge in crumbling_ledges for tile in ledge.tiles}
    ground = [tile for tile in platforms if tile.topleft not in crumble_tiles]
    solid_platforms = platforms
    last_tile = max(platforms, key=lambda tile: tile.right)
    key = pygame.Rect(last_tile.centerx - 9, last_tile.top - 13, 18, 9)
    conversations = Conversations(npcs, font)
    key_quest = conversations.quests["return_key"]
    sky_seed = random.getrandbits(32)
    particles = Particles(screen.get_size(), camera)
    dead = False
    game_over = font.render("Game over. Press R to restart.", True, (255, 255, 255))
    while True:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        player.jump_buffer_timer = max(0.0, player.jump_buffer_timer - dt)
        conversations.close_distant(player)

        advance_call = False
        dash_pressed = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if dead:
                    if event.key == pygame.K_r:
                        return True
                elif phone_call.active:
                    if event.key == pygame.K_e:
                        advance_call = True
                else:
                    if event.key in (pygame.K_w, pygame.K_SPACE):
                        player.queue_jump()
                    elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                        dash_pressed = True
                    conversations.handle_key(event.key, player)
        if advance_call:
            phone_call.advance()
        phone_call.update(dt)

        if dead:
            screen.fill((25, 25, 30))
            screen.blit(game_over, game_over.get_rect(center=screen.get_rect().center))
            pygame.display.flip()
            continue

        screen_size = screen.get_size()
        dx = 0.0
        if not phone_call.active:
            for ledge in crumbling_ledges:
                if ledge.update(dt, player):
                    particles.spawn_dust(ledge.rect.centerx, ledge.rect.top, 0)
            missing = {tile.topleft for ledge in crumbling_ledges if ledge.broken for tile in ledge.tiles}
            solid_platforms = [tile for tile in platforms if tile.topleft not in missing] if missing else platforms
            dx = player.walk(pygame.key.get_pressed(), dt, dash_pressed)
            if dx and player.on_ground and random.random() < 0.15:
                particles.spawn_dust(player.center[0], player.y + player.h, 1 if dx > 0 else -1)
            particles.update_dust(dt)

            # Sample the player before collision so the camera keeps its old timing.
            follow_position = player.center
            player.resolve_walls(dx, solid_platforms)
            if player.fall(dt, solid_platforms):
                particles.spawn_dust(player.center[0], player.y + player.h, 0)

            player_x, _ = player.center
            feet_y = player.y + player.h
            # The solid floor below the middle gap is at y = 500.
            if 750 <= player_x < 2650 and feet_y >= 500:
                dead = True
            else:
                player.respawn_if_below(screen_size[1])
                if key_quest["state"] == "active" and player.overlaps(key):
                    key_quest["state"] = "carrying"
                # start the call on the last tile
                if player.on_ground and player_x >= last_tile.left:
                    phone_call.start()
                    if phone_call.active:
                        player.dash_time = 0.0
            camera.follow(follow_position, screen_size)
        particles.update_rain(dt, screen_size, camera, solid_platforms)

        draw_skyline(screen, camera, sky_seed)
        for ledge in crumbling_ledges:
            ledge.draw(screen, camera)
        draw_ground(screen, camera, ground, decorations)
        if key_quest["state"] == "active":
            draw_key(screen, camera, key)
        particles.draw_dust(screen, camera)
        hero_frame = hero.frame(dt, 0 if phone_call.active else dx, player.on_ground)
        draw_characters(screen, camera, player, npcs, hero_frame)
        particles.draw_rain(screen, camera)
        # Draw the dialogue after the rain so it stays readable``
        if phone_call.active:
            phone_call.draw(screen, player, camera)
        else:
            conversations.draw(screen, player, camera)
        pygame.display.flip()


def main():
    pygame.init()
    try:
        screen = pygame.display.set_mode((800, 600))
        clock = pygame.time.Clock()
        font = pygame.font.Font(None, 16)

        phone_call = PhoneCall(font)
        restart = True
        while restart:
            restart = play_round(screen, clock, font, phone_call)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
