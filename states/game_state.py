import pygame
from config import *
from states.base_state import BaseState
from utils.map_manager import load_map
from entities.enemy import Enemy
from entities.tower import Tower


# klasa pomocnicza do przycisków w samej grze
class SimpleButton:
    def __init__(self, x, y, width, height, text, action):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.font = pygame.font.SysFont(None, 24)

    def draw(self, surface, active=False):
        # zielony jak aktywny, inaczej szarawy. czerwony dla wyjścia.
        color = (100, 200, 100) if active else (100, 100, 150)
        if self.action == "QUIT":
            color = (200, 50, 50)

        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 2, border_radius=5)
        text_surf = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


class GameState(BaseState):
    # dodaję domyślną nazwę mapy, żeby nie wywalało błędu
    def __init__(self, state_manager, map_name="level_1.json"):
        super().__init__(state_manager)

        # wczytuję mapę, którą gracz wybrał w menu
        grid, path = load_map(map_name)
        self.grid = grid if grid else [[TILE_GRASS for _ in range(COLS)] for _ in range(ROWS)]
        self.path_points = path if path else []

        self.enemies = []
        self.towers = []

        # ustawiam portfel i życie
        self.money = STARTING_MONEY
        self.base_hp = BASE_HP
        self.game_over = False
        self.wave_completed = False

        # system fal wrogów (typ, ilość)
        self.waves = [
            [("normal", 5)],
            [("normal", 10), ("fast", 5)],
            [("fast", 15)],
            [("tank", 3), ("normal", 10)],
            [("tank", 5), ("fast", 20)]
        ]
        self.current_wave_idx = 0
        self.spawn_queue = []  # wrogowie czekający na wypuszczenie
        self.spawn_timer = 0

        # przyciski interfejsu (gui)
        self.selected_tower = "rapid"
        self.buttons = [
            SimpleButton(10, WINDOW_HEIGHT - UI_HEIGHT + 20, 120, 40, "Szybka ($50)", "rapid"),
            SimpleButton(140, WINDOW_HEIGHT - UI_HEIGHT + 20, 120, 40, "Snajper ($100)", "sniper"),
            SimpleButton(WINDOW_WIDTH - 120, WINDOW_HEIGHT - UI_HEIGHT + 20, 100, 40, "MENU", "QUIT")
        ]

    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos

            # jak gra się skończyła (wygrana/przegrana), to kliknięcie wraca do menu
            if self.game_over or self.wave_completed:
                from states.menu_state import MenuState
                self.state_manager.current_state = MenuState(self.state_manager)
                return

            # sprawdzam przyciski na dole
            for btn in self.buttons:
                if btn.is_clicked(mouse_pos):
                    if btn.action == "QUIT":
                        from states.menu_state import MenuState
                        self.state_manager.current_state = MenuState(self.state_manager)
                        return
                    else:
                        self.selected_tower = btn.action
                        return

                        # stawiam wieżę, jeśli kliknąłem po mapie i żyję
            if not self.game_over and mouse_pos[1] < WINDOW_HEIGHT - UI_HEIGHT:
                col = mouse_pos[0] // TILE_SIZE
                row = mouse_pos[1] // TILE_SIZE

                if 0 <= row < ROWS and 0 <= col < COLS:
                    cost = TOWER_TYPES[self.selected_tower]["cost"]
                    # weryfikuję czy to trawa i czy mnie stać
                    if self.grid[row][col] == TILE_GRASS and self.money >= cost:
                        self.towers.append(Tower(col, row, self.selected_tower))
                        self.grid[row][col] = TILE_OBSTACLE  # blokuję to pole dla innych
                        self.money -= cost

    def update(self, dt):
        if self.game_over or self.wave_completed:
            return

        # menedżer fal - sprawdzam, czy trzeba załadować następną
        if not self.spawn_queue and len(self.enemies) == 0:
            if self.current_wave_idx < len(self.waves):
                # ładuję wszystkich wrogów z danej fali do kolejki
                for e_type, count in self.waves[self.current_wave_idx]:
                    self.spawn_queue.extend([e_type] * count)
                self.current_wave_idx += 1
                self.spawn_timer = 0
            else:
                self.wave_completed = True  # skończyły się fale = wygrana!

        # wypuszczam kolejnego wroga z kolejki co jakiś czas (np. 45 klatek)
        if self.spawn_queue and len(self.path_points) >= 2:
            self.spawn_timer += 1
            if self.spawn_timer >= 45:
                e_type = self.spawn_queue.pop(0)
                self.enemies.append(Enemy(self.path_points, e_type))
                self.spawn_timer = 0

        # każę wieżom celować i strzelać
        for t in self.towers:
            t.update(self.enemies)

        # ruszam wrogami i sprawdzam, co się z nimi stało
        for e in self.enemies[:]:  # działam na kopii listy, żeby bezpiecznie usuwać elementy
            e.update()
            if e.dead:
                self.enemies.remove(e)
                self.money += e.reward  # zarabiam za killa
            elif e.reached_base:
                self.enemies.remove(e)
                self.base_hp -= 1  # tracę życie, bo wróg przeszedł
                if self.base_hp <= 0:
                    self.game_over = True

    def draw(self, surface):
        surface.fill(COLORS["BG"])

        # rysuję moją mapę z kafelków
        for row in range(ROWS):
            for col in range(COLS):
                tile_type = self.grid[row][col]
                color = COLORS[tile_type]
                pygame.draw.rect(surface, color, (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))

        # rysuję ścieżkę jako grubą linię
        if len(self.path_points) > 1:
            pygame.draw.lines(surface, COLORS[TILE_PATH], False, self.path_points, 30)

        # rysuję obiekty gry
        for t in self.towers:
            t.draw(surface)
        for e in self.enemies:
            e.draw(surface)

        # panel dolny (hud)
        ui_rect = pygame.Rect(0, WINDOW_HEIGHT - UI_HEIGHT, WINDOW_WIDTH, UI_HEIGHT)
        pygame.draw.rect(surface, COLORS["UI_BG"], ui_rect)
        pygame.draw.line(surface, (255, 255, 255), (0, WINDOW_HEIGHT - UI_HEIGHT),
                         (WINDOW_WIDTH, WINDOW_HEIGHT - UI_HEIGHT), 2)

        # rysuję moje przyciski na panelu
        for btn in self.buttons:
            btn.draw(surface, active=(btn.action == self.selected_tower))

        font = pygame.font.SysFont(None, 30)

        # napisy z ekonomią i statystykami
        money_surf = font.render(f"${self.money}", True, (255, 215, 0))
        surface.blit(money_surf, (280, WINDOW_HEIGHT - UI_HEIGHT + 30))

        hp_color = (0, 255, 0) if self.base_hp > 3 else (255, 0, 0)
        hp_surf = font.render(f"HP: {max(0, self.base_hp)}", True, hp_color)
        surface.blit(hp_surf, (360, WINDOW_HEIGHT - UI_HEIGHT + 30))

        wave_surf = font.render(f"Fala: {self.current_wave_idx}/{len(self.waves)}", True, (255, 255, 255))
        surface.blit(wave_surf, (450, WINDOW_HEIGHT - UI_HEIGHT + 30))

        # przyciemnienie i ekran końcowy
        if self.game_over:
            self._draw_overlay(surface, "GAME OVER", (255, 0, 0))
        elif self.wave_completed:
            self._draw_overlay(surface, "WYGRANA!", (0, 255, 0))

    def _draw_overlay(self, surface, text, color):
        # czarne tło z przezroczystością
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        # główny, duży napis
        font = pygame.font.SysFont(None, 100)
        text_surf = font.render(text, True, color)
        surface.blit(text_surf, text_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 30)))

        # mniejszy napis pod spodem z informacją o powrocie
        sub_font = pygame.font.SysFont(None, 40)
        sub_surf = sub_font.render("Kliknij lewy przycisk myszy, aby wrócić do Menu", True, (255, 255, 255))
        surface.blit(sub_surf, sub_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 40)))