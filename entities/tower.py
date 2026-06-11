import pygame
import math
from config import TILE_SIZE, TOWER_TYPES


class Bullet:
    def __init__(self, start_x, start_y, target_x, target_y, speed, damage, target_radius):
        self.x = start_x
        self.y = start_y
        self.damage = damage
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

        stats = TOWER_TYPES[t_type]
        self.range = stats["range"]
        self.cooldown_max = stats["cooldown"]
        self.damage = stats["damage"]
        self.color = stats["color"]
        self.bullet_speed = stats["bullet_speed"]

        self.cooldown = 0
        self.bullets = []
        self.angle = 0

        # --- NOWY SYSTEM STRATEGII ---
        # Lista dostępnych trybów: pierwszy na ścieżce, najwięcej hp, najbliżej wieży
        self.strategies = ["first", "max_hp", "close"]

        # Ustawiam domyślny indeks w zależności od typu
        if t_type == "sniper":
            self.strategy_idx = 1  # domyślnie max_hp
        else:
            self.strategy_idx = 0  # domyślnie first

        self.strategy = self.strategies[self.strategy_idx]

        # Czcionka do rysowania nazwy strategii
        self.font = pygame.font.SysFont(None, 16)

    # Funkcja wywoływana po kliknięciu w wieżę
    def cycle_strategy(self):
        self.strategy_idx = (self.strategy_idx + 1) % len(self.strategies)
        self.strategy = self.strategies[self.strategy_idx]

    def update(self, enemies):
        if self.cooldown > 0:
            self.cooldown -= 1

        for b in self.bullets:
            b.update(enemies)
            if b.x < 0 or b.x > 800 or b.y < 0 or b.y > 600:
                b.active = False

        self.bullets = [b for b in self.bullets if b.active]

        target = self.find_target(enemies)
        if target:
            dx = target.x - self.x
            dy = target.y - self.y
            self.angle = math.atan2(dy, dx)

            if self.cooldown == 0:
                self.shoot(target)
                self.cooldown = self.cooldown_max

    def find_target(self, enemies):
        valid_enemies = []
        for e in enemies:
            if not e.dead and not e.reached_base:
                dist = math.hypot(e.x - self.x, e.y - self.y)
                if dist <= self.range:
                    valid_enemies.append(e)

        if not valid_enemies:
            return None

        # Zmieniona ewaluacja, doszła strategia "close"
        if self.strategy == "first":
            return max(valid_enemies, key=lambda e: e.distance_traveled)
        elif self.strategy == "max_hp":
            return max(valid_enemies, key=lambda e: e.hp)
        elif self.strategy == "close":
            # Wybiera tego, który jest fizycznie najbliżej samej wieży
            return min(valid_enemies, key=lambda e: math.hypot(e.x - self.x, e.y - self.y))

        return None

    def shoot(self, enemy):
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

                pred_dx = intercept_x - self.x
                pred_dy = intercept_y - self.y
                self.angle = math.atan2(pred_dy, pred_dx)

        self.bullets.append(
            Bullet(self.x, self.y, intercept_x, intercept_y, self.bullet_speed, self.damage, enemy.radius))

    def draw(self, surface):
        base_rect = pygame.Rect(self.col * TILE_SIZE, self.row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(surface, self.color, base_rect, border_radius=5)

        barrel_length = 22
        end_x = self.x + math.cos(self.angle) * barrel_length
        end_y = self.y + math.sin(self.angle) * barrel_length

        pygame.draw.line(surface, (30, 30, 30), (self.x, self.y), (end_x, end_y), 6)
        pygame.draw.circle(surface, (50, 50, 50), (int(self.x), int(self.y)), 6)

        for b in self.bullets:
            b.draw(surface)

        # Rysuję mały tekst z trybem celowania pod wieżą
        labels = {"first": "PIERWSZY", "max_hp": "MAX HP", "close": "BLISKO"}
        strat_surf = self.font.render(labels[self.strategy], True, (255, 255, 255))
        strat_rect = strat_surf.get_rect(center=(self.x, self.y + 20))

        # Półprzezroczyste tło pod tekstem, żeby był czytelny
        bg_rect = strat_rect.copy()
        bg_rect.inflate_ip(4, 2)
        pygame.draw.rect(surface, (0, 0, 0, 150), bg_rect)
        surface.blit(strat_surf, strat_rect)