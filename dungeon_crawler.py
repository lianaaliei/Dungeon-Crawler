import pygame
import random
import sys

pygame.init()

TILE = 32
GRID_W, GRID_H = 20, 14
HUD_H = 56
WIDTH, HEIGHT = GRID_W * TILE, GRID_H * TILE + HUD_H

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dark Dungeon 🏰")
clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 20, bold=True)
big_font = pygame.font.SysFont("arial", 44, bold=True)
small_font = pygame.font.SysFont("arial", 16)

BLACK = (10, 10, 14)
DARK = (28, 26, 38)
FLOOR_LIT = (70, 65, 90)
FLOOR_DIM = (36, 34, 46)
WALL_LIT = (18, 16, 26)
WALL_DIM = (14, 13, 20)
PLAYER_COLOR = (80, 220, 255)
GOBLIN_COLOR = (110, 220, 110)
ORC_COLOR = (220, 90, 90)
GOLD_COLOR = (255, 210, 60)
POTION_COLOR = (255, 80, 130)
WEAPON_COLOR = (200, 200, 255)
STAIRS_COLOR = (255, 240, 150)
WHITE = (240, 240, 240)
RED = (230, 60, 60)
GREEN = (80, 230, 120)


class Room:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def center(self):
        return (self.x + self.w // 2, self.y + self.h // 2)

    def contains(self, x, y):
        return self.x <= x < self.x + self.w and self.y <= y < self.y + self.h

    def intersects(self, other, pad=1):
        return self.rect.inflate(pad * 2, pad * 2).colliderect(other.rect)


def generate_dungeon(depth):
    grid = [[False] * GRID_W for _ in range(GRID_H)]
    rooms = []
    attempts = 0
    target_rooms = 6 + min(depth, 5)

    while len(rooms) < target_rooms and attempts < 200:
        attempts += 1
        w = random.randint(3, 6)
        h = random.randint(3, 5)
        x = random.randint(1, GRID_W - w - 2)
        y = random.randint(1, GRID_H - h - 2)
        new_room = Room(x, y, w, h)
        if any(new_room.intersects(r) for r in rooms):
            continue
        for ry in range(y, y + h):
            for rx in range(x, x + w):
                grid[ry][rx] = True
        if rooms:
            prev_x, prev_y = rooms[-1].center()
            new_x, new_y = new_room.center()
            if random.random() < 0.5:
                carve_h(grid, prev_x, new_x, prev_y)
                carve_v(grid, prev_y, new_y, new_x)
            else:
                carve_v(grid, prev_y, new_y, prev_x)
                carve_h(grid, prev_x, new_x, new_y)
        rooms.append(new_room)
