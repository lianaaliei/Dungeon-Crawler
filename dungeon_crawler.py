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
