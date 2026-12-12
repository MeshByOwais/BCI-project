import random

import pygame

from dialogue import Conversations
from effects import Particles
from hero_sprites import HeroAnimation
from level import load_level
from player import Player
from scene import Camera, draw_characters, draw_ground, draw_skyline


def play_round(screen, clock, font):
    player = Player()
    hero = HeroAnimation()
    camera = Camera()
    platforms, decorations, npcs = load_level(font)
    conversations = Conversations(npcs, font)
    sky_seed = random.getrandbits(32)
    particles = Particles(screen.get_size(), camera)

    dead = False
    game_over = font.render("Game over. Press R to restart.", True, (255, 255, 255))
    while True:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        player.jump_buffer_timer = max(0.0, player.jump_buffer_timer - dt)
        conversations.close_distant(player)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if dead:
                    if event.key == pygame.K_r:
                        return True
                else:
                    if event.key in (pygame.K_w, pygame.K_SPACE):
                        player.queue_jump()
                    conversations.handle_key(event.key, player)
        if dead:
            screen.fill((25, 25, 30))
            screen.blit(game_over, game_over.get_rect(center=screen.get_rect().center))
            pygame.display.flip()
            continue

        dx = player.walk(pygame.key.get_pressed(), dt)
        if dx and player.on_ground and random.random() < 0.15:
            particles.spawn_dust(player.center[0], player.y + player.h, 1 if dx > 0 else -1)
        particles.update_dust(dt)

        # Sample the player before collision so the camera keeps its old timing.
        follow_position = player.center
        player.resolve_walls(dx, platforms)
        if player.fall(dt, platforms):
            particles.spawn_dust(player.center[0], player.y + player.h, 0)

        screen_size = screen.get_size()
        player_x, _ = player.center
        feet_y = player.y + player.h
        # The solid floor below the middle gap is at y = 500.
        if 750 <= player_x < 2650 and feet_y >= 500:
            dead = True
        else:
            player.respawn_if_below(screen_size[1])
        camera.follow(follow_position, screen_size)
        particles.update_rain(dt, screen_size, camera, platforms)

        draw_skyline(screen, camera, sky_seed)
        draw_ground(screen, camera, platforms, decorations)
        particles.draw_dust(screen, camera)
        hero_frame = hero.frame(dt, dx, player.on_ground)
        draw_characters(screen, camera, player, npcs, hero_frame)
        particles.draw_rain(screen, camera)
        # Draw the dialogue after the rain so it stays readable``
        conversations.draw(screen, player, camera)
        pygame.display.flip()


def main():
    pygame.init()
    try:
        screen = pygame.display.set_mode((800, 600))
        clock = pygame.time.Clock()
        font = pygame.font.Font(None, 16)

        restart = True
        while restart:
            restart = play_round(screen, clock, font)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
