import pygame
import math
from config import TILE_SIZE, TOWER_TYPES


class Bullet:
    def __init__(self, start_x, start_y, target_x, target_y, speed, damage, target_radius):
        self.x = start_x
        self.y = start_y
        self.damage = damage  # obrażenia zależą od wieży
        self.target_radius = target_radius

        dx = target_x - start_x
        dy = target_y - start_y
        dist = math.hypot(dx, dy)

        self.vx = (dx / dist) * speed if dist > 0 else 0
        self.vy = (dy / dist) * speed if dist > 0 else 0
        self.active = True

    def update(self, enemies):
        self.x += self.vx
        self.y += self.vy

        for e in enemies:
            if not e.dead and not e.reached_base:
                dist = math.hypot(self.x - e.x, self.y - e.y)
                # sprawdzam kolizję uwzględniając rozmiar konkretnego wroga
                if dist < e.radius + 5:
                    self.active = False
                    e.hp -= self.damage
                    if e.hp <= 0:
                        e.dead = True
                    break

    def draw(self, surface):
        pygame.draw.circle(surface, (255, 255, 0), (int(self.x), int(self.y)), 5)


class Tower:
    def __init__(self, col, row, t_type="rapid"):
        self.col = col
        self.row = row
        self.x = col * TILE_SIZE + TILE_SIZE // 2
        self.y = row * TILE_SIZE + TILE_SIZE // 2

        # ładuję statystyki wieży
        stats = TOWER_TYPES[t_type]
        self.range = stats["range"]
        self.cooldown_max = stats["cooldown"]
        self.damage = stats["damage"]
        self.color = stats["color"]
        self.bullet_speed = stats["bullet_speed"]

        self.cooldown = 0
        self.bullets = []

    def update(self, enemies):
        if self.cooldown > 0:
            self.cooldown -= 1

        for b in self.bullets:
            b.update(enemies)
            if b.x < 0 or b.x > 800 or b.y < 0 or b.y > 600:
                b.active = False

        self.bullets = [b for b in self.bullets if b.active]

        if self.cooldown == 0:
            target = self.find_target(enemies)
            if target:
                self.shoot(target)
                self.cooldown = self.cooldown_max

    def find_target(self, enemies):
        for e in enemies:
            if not e.dead and not e.reached_base:
                dist = math.hypot(e.x - self.x, e.y - self.y)
                if dist <= self.range:
                    return e
        return None

    def shoot(self, enemy):
        # przekazuję do strzelania parametry konkretnej wieży
        dx = enemy.x - self.x
        dy = enemy.y - self.y

        a = enemy.vx ** 2 + enemy.vy ** 2 - self.bullet_speed ** 2
        b = 2 * (dx * enemy.vx + dy * enemy.vy)
        c = dx ** 2 + dy ** 2

        if a == 0: a = 0.0001

        delta = b ** 2 - 4 * a * c
        intercept_x, intercept_y = enemy.x, enemy.y

        if delta >= 0:
            t1 = (-b - math.sqrt(delta)) / (2 * a)
            t2 = (-b + math.sqrt(delta)) / (2 * a)

            t = -1
            if t1 > 0 and t2 > 0:
                t = min(t1, t2)
            elif t1 > 0:
                t = t1
            elif t2 > 0:
                t = t2

            if t > 0:
                intercept_x = enemy.x + enemy.vx * t
                intercept_y = enemy.y + enemy.vy * t

        self.bullets.append(
            Bullet(self.x, self.y, intercept_x, intercept_y, self.bullet_speed, self.damage, enemy.radius))

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, (self.col * TILE_SIZE, self.row * TILE_SIZE, TILE_SIZE, TILE_SIZE),
                         border_radius=5)
        for b in self.bullets:
            b.draw(surface)