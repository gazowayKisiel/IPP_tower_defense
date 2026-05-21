import pygame
import math
from config import ENEMY_TYPES


class Enemy:
    def __init__(self, path_points, e_type="normal"):
        self.path = path_points
        self.target_idx = 1
        self.x, self.y = self.path[0]

        # pobieram statystyki konkretnego typu z configu
        stats = ENEMY_TYPES[e_type]
        self.speed = stats["speed"]
        self.max_hp = stats["hp"]
        self.hp = self.max_hp
        self.radius = stats["radius"]
        self.color = stats["color"]
        self.reward = stats["reward"]

        self.vx = 0
        self.vy = 0
        self.reached_base = False
        self.dead = False

    def update(self):
        if self.target_idx >= len(self.path):
            self.reached_base = True
            return

        target_x, target_y = self.path[self.target_idx]

        dx = target_x - self.x
        dy = target_y - self.y
        dist = math.hypot(dx, dy)

        if dist < self.speed:
            self.x, self.y = target_x, target_y
            self.target_idx += 1
        else:
            self.vx = (dx / dist) * self.speed
            self.vy = (dy / dist) * self.speed
            self.x += self.vx
            self.y += self.vy

    def draw(self, surface):
        if self.reached_base: return

        # rysuję wroga w jego własnym kolorze i rozmiarze
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)

        # pasek hp nad głową skalowany do maksymalnego hp tego konkretnego typu
        pygame.draw.rect(surface, (255, 0, 0), (self.x - 15, self.y - 20, 30, 5))
        hp_ratio = max(0, self.hp / self.max_hp)
        pygame.draw.rect(surface, (0, 255, 0), (self.x - 15, self.y - 20, 30 * hp_ratio, 5))