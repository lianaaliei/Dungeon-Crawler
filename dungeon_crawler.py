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

    return grid, rooms


def carve_h(grid, x1, x2, y):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        grid[y][x] = True


def carve_v(grid, y1, y2, x):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        grid[y][x] = True


class Entity:
    def __init__(self, x, y, hp, dmg, color, kind):
        self.x, self.y = x, y
        self.hp, self.max_hp = hp, hp
        self.dmg = dmg
        self.color = color
        self.kind = kind
        self.flash = 0

    def alive(self):
        return self.hp > 0


class Item:
    def __init__(self, x, y, kind):
        self.x, self.y, self.kind = x, y, kind


class Particle:
    def __init__(self, x, y, color, text=None):
        self.x, self.y = x * TILE + TILE // 2, y * TILE + TILE // 2 + HUD_H
        self.color = color
        self.life = 30
        self.text = text
        self.vy = -1.2

    def update(self):
        self.y += self.vy
        self.life -= 1

    def draw(self):
        if self.text:
            surf = small_font.render(self.text, True, self.color)
            screen.blit(surf, (self.x - surf.get_width() // 2, int(self.y)))
        else:
            alpha_size = max(1, self.life // 5)
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), alpha_size)


class Game:
    def __init__(self):
        self.depth = 1
        self.player_hp = 20
        self.player_max_hp = 20
        self.player_dmg = 4
        self.gold = 0
        self.particles = []
        self.new_level(first=True)

    def new_level(self, first=False):
        self.depth += 0 if first else 1
        self.grid, self.rooms = generate_dungeon(self.depth)
        px, py = self.rooms[0].center()
        self.px, self.py = px, py
        sx, sy = self.rooms[-1].center()
        self.stairs = (sx, sy)
        self.visited = set()
        self.enemies = []
        self.items = []

        for i, room in enumerate(self.rooms[1:], start=1):
            if random.random() < 0.75:
                n_enemies = random.randint(1, 1 + self.depth // 3)
                for _ in range(n_enemies):
                    ex = random.randint(room.x, room.x + room.w - 1)
                    ey = random.randint(room.y, room.y + room.h - 1)
                    if (ex, ey) == self.stairs:
                        continue
                    tough = random.random() < min(0.15 + self.depth * 0.05, 0.6)
                    if tough:
                        e = Entity(ex, ey, 8 + self.depth, 3 + self.depth // 2, ORC_COLOR, "orc")
                    else:
                        e = Entity(ex, ey, 4 + self.depth // 2, 2, GOBLIN_COLOR, "goblin")
                    self.enemies.append(e)

            if random.random() < 0.55:
                ix = random.randint(room.x, room.x + room.w - 1)
                iy = random.randint(room.y, room.y + room.h - 1)
                kind = random.choice(["gold", "gold", "potion", "weapon"])
                self.items.append(Item(ix, iy, kind))

        self.particles.append(Particle(self.px, self.py, STAIRS_COLOR, f"Depth {self.depth}"))

    def room_at(self, x, y):
        for r in self.rooms:
            if r.contains(x, y):
                return r
        return None

    def is_floor(self, x, y):
        if 0 <= y < GRID_H and 0 <= x < GRID_W:
            return self.grid[y][x]
        return False

    def enemy_at(self, x, y):
        for e in self.enemies:
            if e.x == x and e.y == y and e.alive():
                return e
        return None

    def try_move_player(self, dx, dy):
        nx, ny = self.px + dx, self.py + dy
        target = self.enemy_at(nx, ny)
        if target:
            self.attack(target)
            self.enemy_turn()
            return
        if self.is_floor(nx, ny):
            self.px, self.py = nx, ny
            self.check_pickup()
            if (self.px, self.py) == self.stairs:
                self.new_level()
                return
            self.enemy_turn()

    def attack(self, target):
        target.hp -= self.player_dmg
        target.flash = 6
        self.particles.append(Particle(target.x, target.y, WHITE, f"-{self.player_dmg}"))
        if target.hp <= 0:
            self.gold += random.randint(2, 6)
            self.particles.append(Particle(target.x, target.y, GOLD_COLOR, "Gold!"))

    def enemy_turn(self):
        self.enemies = [e for e in self.enemies if e.alive()]
        for e in self.enemies:
            if e.flash > 0:
                e.flash -= 1
            dist = abs(e.x - self.px) + abs(e.y - self.py)
            if dist == 1:
                self.player_hp -= e.dmg
                self.particles.append(Particle(self.px, self.py, RED, f"-{e.dmg}"))
                continue
            if dist <= 6:
                dx = (self.px > e.x) - (self.px < e.x) * -1
                dx = 1 if self.px > e.x else (-1 if self.px < e.x else 0)
                dy = 1 if self.py > e.y else (-1 if self.py < e.y else 0)
                options = []
                if dx != 0:
                    options.append((dx, 0))
                if dy != 0:
                    options.append((0, dy))
                random.shuffle(options)
                for mdx, mdy in options:
                    nx, ny = e.x + mdx, e.y + mdy
                    if self.is_floor(nx, ny) and not self.enemy_at(nx, ny) and (nx, ny) != (self.px, self.py):
                        e.x, e.y = nx, ny
                        break
            elif random.random() < 0.3:
                mdx, mdy = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
                nx, ny = e.x + mdx, e.y + mdy
                if self.is_floor(nx, ny) and not self.enemy_at(nx, ny):
                    e.x, e.y = nx, ny

    def check_pickup(self):
        for item in self.items[:]:
            if item.x == self.px and item.y == self.py:
                if item.kind == "gold":
                    amt = random.randint(5, 15)
                    self.gold += amt
                    self.particles.append(Particle(self.px, self.py, GOLD_COLOR, f"+{amt} Gold"))
                elif item.kind == "potion":
                    heal = 8
                    self.player_hp = min(self.player_max_hp, self.player_hp + heal)
                    self.particles.append(Particle(self.px, self.py, POTION_COLOR, f"+{heal} Health"))
                elif item.kind == "weapon":
                    self.player_dmg += 2
                    self.particles.append(Particle(self.px, self.py, WEAPON_COLOR, "Sword Power!"))
                self.items.remove(item)

    def visible_now(self, x, y):
        room = self.room_at(self.px, self.py)
        if room and room.contains(x, y):
            return True
        return abs(x - self.px) <= 2 and abs(y - self.py) <= 2

    def update_particles(self):
        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)

    def draw(self):
        screen.fill(BLACK)
        for y in range(GRID_H):
            for x in range(GRID_W):
                if not self.grid[y][x]:
                    continue
                visible = self.visible_now(x, y)
                if visible:
                    self.visited.add((x, y))
                if (x, y) in self.visited:
                    color = FLOOR_LIT if visible else FLOOR_DIM
                    rect = pygame.Rect(x * TILE, y * TILE + HUD_H, TILE, TILE)
                    pygame.draw.rect(screen, color, rect)
                    pygame.draw.rect(screen, BLACK, rect, width=1)

        if (self.stairs) in self.visited:
            sx, sy = self.stairs
            rect = pygame.Rect(sx * TILE, sy * TILE + HUD_H, TILE, TILE)
            pygame.draw.rect(screen, STAIRS_COLOR, rect.inflate(-10, -10), border_radius=6)

        for item in self.items:
            if (item.x, item.y) in self.visited:
                cx = item.x * TILE + TILE // 2
                cy = item.y * TILE + TILE // 2 + HUD_H
                color = {"gold": GOLD_COLOR, "potion": POTION_COLOR, "weapon": WEAPON_COLOR}[item.kind]
                pygame.draw.circle(screen, color, (cx, cy), 8)

        for e in self.enemies:
            if self.visible_now(e.x, e.y):
                cx = e.x * TILE + TILE // 2
                cy = e.y * TILE + TILE // 2 + HUD_H
                color = WHITE if e.flash > 0 else e.color
                pygame.draw.circle(screen, color, (cx, cy), 12)
                pygame.draw.circle(screen, BLACK, (cx, cy), 12, width=2)
                bar_w = 20
                ratio = max(0, e.hp / e.max_hp)
                pygame.draw.rect(screen, (60, 20, 20), (cx - bar_w // 2, cy - 20, bar_w, 4))
                pygame.draw.rect(screen, GREEN, (cx - bar_w // 2, cy - 20, bar_w * ratio, 4))

        pcx = self.px * TILE + TILE // 2
        pcy = self.py * TILE + TILE // 2 + HUD_H
        pygame.draw.circle(screen, PLAYER_COLOR, (pcx, pcy), 13)
        pygame.draw.circle(screen, WHITE, (pcx, pcy), 13, width=2)

        for p in self.particles:
            p.draw()

        pygame.draw.rect(screen, DARK, (0, 0, WIDTH, HUD_H))
        hp_ratio = max(0, self.player_hp / self.player_max_hp)
        pygame.draw.rect(screen, (60, 20, 20), (12, 14, 160, 20), border_radius=4)
        pygame.draw.rect(screen, RED, (12, 14, 160 * hp_ratio, 20), border_radius=4)
        hp_text = small_font.render(f"{max(0,self.player_hp)}/{self.player_max_hp}", True, WHITE)
        screen.blit(hp_text, (18, 17))

        info = font.render(f"⚔ {self.player_dmg}   💰 {self.gold}   Depth: {self.depth}", True, WHITE)
        screen.blit(info, (190, 14))


def show_text_center(text, font_obj, color, y_offset=0):
    surf = font_obj.render(text, True, color)
    rect = surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + y_offset))
    screen.blit(surf, rect)


def start_screen():
    while True:
        screen.fill(BLACK)
        show_text_center("Dark Dungeon 🏰", big_font, PLAYER_COLOR, -100)
        show_text_center("Move with the Arrow Keys or WASD.", font, WHITE, -30)
        show_text_center("Move toward an enemy to attack it.", font, WHITE, 0)
        show_text_center("Find the golden stairs to go deeper.", font, GOLD_COLOR, 30)
        show_text_center("The deeper you go, the harder it gets!", font, RED, 60)
        show_text_center("Press Space to Start", font, GREEN, 110)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return
        clock.tick(30)


def game_over_screen(game):
    while True:
        screen.fill(BLACK)
        show_text_center("You Died!☠️", big_font, RED, -60)
        show_text_center(f"Depth Reached: {game.depth}", font, WHITE, 0)
        show_text_center(f"Collected Gold: {game.gold}", font, GOLD_COLOR, 32)
        show_text_center("Press Space to Start Over", font, GREEN, 80)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return
        clock.tick(30)


def main():
    start_screen()
    while True:
        game = Game()
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    dx = dy = 0
                    if event.key in (pygame.K_LEFT, pygame.K_a):
                        dx = -1
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        dx = 1
                    elif event.key in (pygame.K_UP, pygame.K_w):
                        dy = -1
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        dy = 1
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    if dx != 0 or dy != 0:
                        game.try_move_player(dx, dy)
                        if game.player_hp <= 0:
                            running = False

            game.update_particles()
            game.draw()
            pygame.display.flip()
            clock.tick(60)

        game_over_screen(game)


if __name__ == "__main__":
    main()
