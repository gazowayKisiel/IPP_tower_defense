import pygame
import json
import os
from config import *
from states.base_state import BaseState
from utils.map_manager import load_map
from entities.enemy import Enemy
from entities.tower import Tower


class SimpleButton:
    def __init__(self, x, y, width, height, text, action):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.font = pygame.font.SysFont(None, 24)

    def draw(self, surface, active=False):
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
    def __init__(self, state_manager, map_name="level_1.json", difficulty_file="waves_medium.json"):
        super().__init__(state_manager)

        grid, path = load_map(map_name)
        self.grid = grid if grid else [[TILE_GRASS for _ in range(COLS)] for _ in range(ROWS)]
        self.path_points = path if path else []

        self.enemies = []
        self.towers = []

        self.money = STARTING_MONEY
        self.base_hp = BASE_HP
        self.game_over = False
        self.wave_completed = False

        self.difficulty_name = difficulty_file.replace("waves_", "").replace(".json", "").upper()
        self.waves = []
        self._load_waves_config(difficulty_file)

        self.current_wave_idx = 0
        self.spawn_queue = []
        self.spawn_timer = 0

        # --- ZAAWANSOWANE ZMIENNE ANALITYCZNE ---
        self.stats_timer = 0
        self.elapsed_seconds = 0
        self.history_time = [0]
        self.history_money = [self.money]
        self.history_hp = [self.base_hp]

        # Nowe "szpiegi" zbierające konkretne dane
        self.towers_built = {"rapid": 0, "sniper": 0}
        self.enemies_killed = 0
        self.enemies_leaked = 0
        self.money_earned = 0
        self.money_spent = 0

        self.analytics_generated = False

        self.selected_tower = "rapid"
        self.buttons = [
            SimpleButton(10, WINDOW_HEIGHT - UI_HEIGHT + 20, 120, 40, "Szybka ($50)", "rapid"),
            SimpleButton(140, WINDOW_HEIGHT - UI_HEIGHT + 20, 120, 40, "Snajper ($100)", "sniper"),
            SimpleButton(WINDOW_WIDTH - 120, WINDOW_HEIGHT - UI_HEIGHT + 20, 100, 40, "MENU", "QUIT")
        ]

    def _load_waves_config(self, filename):
        waves_path = os.path.join("assets", filename)
        if os.path.exists(waves_path):
            try:
                with open(waves_path, "r", encoding="utf-8") as f:
                    self.waves = json.load(f)
            except Exception:
                self._generate_fallback_waves()
        else:
            self._generate_fallback_waves()

    def _generate_fallback_waves(self):
        self.waves = [[["normal", 5]], [["normal", 10], ["fast", 5]], [["fast", 15]]]

    def save_analytics_chart(self):
        """Generuje zaawansowany, 4-panelowy raport meczowy"""
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            # Tworzymy dużą planszę podzieloną na 2 rzędy i 2 kolumny
            fig, axs = plt.subplots(2, 2, figsize=(12, 8))
            fig.suptitle(f'Szczegółowy Raport Rozgrywki - Poziom: {self.difficulty_name}', fontsize=16,
                         fontweight='bold')

            # --- PANEL 1 (Lewy Górny): Przebieg bitwy w czasie ---
            ax1 = axs[0, 0]
            color_money = '#D4AF37'
            ax1.set_title("Zasoby w czasie", fontweight='bold')
            ax1.set_xlabel('Sekundy')
            ax1.set_ylabel('Złoto ($)', color=color_money)
            ax1.plot(self.history_time, self.history_money, color=color_money, linewidth=2)
            ax1.tick_params(axis='y', labelcolor=color_money)
            ax1.grid(True, linestyle=':', alpha=0.5)

            ax1_twin = ax1.twinx()
            color_hp = '#D9534F'
            ax1_twin.set_ylabel('HP Bazy', color=color_hp)
            ax1_twin.plot(self.history_time, self.history_hp, color=color_hp, linewidth=2, linestyle='--')
            ax1_twin.tick_params(axis='y', labelcolor=color_hp)

            # --- PANEL 2 (Prawy Górny): Zbudowane wieże ---
            ax2 = axs[0, 1]
            ax2.set_title("Profil Obronny (Wieże)", fontweight='bold')
            labels_towers = ['Szybkie', 'Snajperzy']
            values_towers = [self.towers_built["rapid"], self.towers_built["sniper"]]
            ax2.bar(labels_towers, values_towers, color=['#428bca', '#5cb85c'])
            ax2.set_ylabel("Sztuki")

            # --- PANEL 3 (Lewy Dolny): Los Wrogów (Wykres kołowy) ---
            ax3 = axs[1, 0]
            ax3.set_title("Skuteczność Ochrony Bazy", fontweight='bold')
            fate_values = [self.enemies_killed, self.enemies_leaked]
            fate_labels = ['Zabici', 'Przedarli się']

            if sum(fate_values) == 0:
                ax3.pie([1], labels=['Brak danych'], colors=['gray'])
            else:
                ax3.pie(fate_values, labels=fate_labels, autopct='%1.1f%%', startangle=90,
                        colors=['#5cb85c', '#d9534f'])

            # --- PANEL 4 (Prawy Dolny): Przepływ Gotówki ---
            ax4 = axs[1, 1]
            ax4.set_title("Ekonomia (Wydane vs Zarobione)", fontweight='bold')
            fin_labels = ['Zarobione z zabójstw', 'Wydane na budowę']
            fin_values = [self.money_earned, self.money_spent]
            ax4.bar(fin_labels, fin_values, color=['#5bc0de', '#f0ad4e'])
            ax4.set_ylabel("Suma złota ($)")

            # Dopasowanie układu i zapis
            plt.tight_layout()
            output_file = os.path.join("assets", "match_analytics.png")
            plt.savefig(output_file, dpi=150)
            plt.close(fig)

        except ImportError:
            print("[OSTRZEŻENIE] Brak biblioteki 'matplotlib'.")
        except Exception as e:
            print(f"[BŁĄD] Nie udało się zapisać wykresu: {e}")

    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos

            if self.game_over or self.wave_completed:
                from states.menu_state import MenuState
                self.state_manager.current_state = MenuState(self.state_manager)
                return

            for btn in self.buttons:
                if btn.is_clicked(mouse_pos):
                    if btn.action == "QUIT":
                        from states.menu_state import MenuState
                        self.state_manager.current_state = MenuState(self.state_manager)
                        return
                    else:
                        self.selected_tower = btn.action
                        return

            clicked_on_tower = False
            for t in self.towers:
                tower_rect = pygame.Rect(t.col * TILE_SIZE, t.row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                if tower_rect.collidepoint(mouse_pos):
                    t.cycle_strategy()
                    clicked_on_tower = True
                    break

            if not clicked_on_tower and not self.game_over and mouse_pos[1] < WINDOW_HEIGHT - UI_HEIGHT:
                col = mouse_pos[0] // TILE_SIZE
                row = mouse_pos[1] // TILE_SIZE

                if 0 <= row < ROWS and 0 <= col < COLS:
                    cost = TOWER_TYPES[self.selected_tower]["cost"]
                    if self.grid[row][col] == TILE_GRASS and self.money >= cost:
                        self.towers.append(Tower(col, row, self.selected_tower))
                        self.grid[row][col] = TILE_OBSTACLE
                        self.money -= cost

                        # --- ANALITYKA: Rejestracja nowej wieży i wydatku ---
                        self.towers_built[self.selected_tower] += 1
                        self.money_spent += cost

    def update(self, dt):
        if self.game_over or self.wave_completed:
            if not self.analytics_generated:
                self.save_analytics_chart()
                self.analytics_generated = True
            return

        self.stats_timer += 1
        if self.stats_timer >= 60:
            self.elapsed_seconds += 1
            self.history_time.append(self.elapsed_seconds)
            self.history_money.append(self.money)
            self.history_hp.append(self.base_hp)
            self.stats_timer = 0

        if not self.spawn_queue and len(self.enemies) == 0:
            if self.current_wave_idx < len(self.waves):
                for e_type, count in self.waves[self.current_wave_idx]:
                    self.spawn_queue.extend([e_type] * count)
                self.current_wave_idx += 1
                self.spawn_timer = 0
            else:
                self.wave_completed = True

        if self.spawn_queue and len(self.path_points) >= 2:
            self.spawn_timer += 1
            if self.spawn_timer >= 45:
                e_type = self.spawn_queue.pop(0)
                self.enemies.append(Enemy(self.path_points, e_type))
                self.spawn_timer = 0

        for t in self.towers:
            t.update(self.enemies)

        for e in self.enemies[:]:
            e.update()
            if e.dead:
                self.enemies.remove(e)
                self.money += e.reward

                # --- ANALITYKA: Rejestracja zabójstwa i zarobku ---
                self.enemies_killed += 1
                self.money_earned += e.reward

            elif e.reached_base:
                self.enemies.remove(e)
                self.base_hp -= 1

                # --- ANALITYKA: Rejestracja wroga, który uciekł ---
                self.enemies_leaked += 1

                if self.base_hp <= 0:
                    self.game_over = True

    def draw(self, surface):
        surface.fill(COLORS["BG"])

        for row in range(ROWS):
            for col in range(COLS):
                tile_type = self.grid[row][col]
                color = COLORS[tile_type]
                pygame.draw.rect(surface, color, (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))

        if len(self.path_points) > 1:
            pygame.draw.lines(surface, COLORS[TILE_PATH], False, self.path_points, 30)

        for point in self.path_points:
            pygame.draw.circle(surface, COLORS[TILE_PATH], point, 15)

        for t in self.towers:
            t.draw(surface)
        for e in self.enemies:
            e.draw(surface)

        ui_rect = pygame.Rect(0, WINDOW_HEIGHT - UI_HEIGHT, WINDOW_WIDTH, UI_HEIGHT)
        pygame.draw.rect(surface, COLORS["UI_BG"], ui_rect)
        pygame.draw.line(surface, (255, 255, 255), (0, WINDOW_HEIGHT - UI_HEIGHT),
                         (WINDOW_WIDTH, WINDOW_HEIGHT - UI_HEIGHT), 2)

        for btn in self.buttons:
            btn.draw(surface, active=(btn.action == self.selected_tower))

        font = pygame.font.SysFont(None, 30)

        money_surf = font.render(f"${self.money}", True, (255, 215, 0))
        surface.blit(money_surf, (280, WINDOW_HEIGHT - UI_HEIGHT + 30))

        hp_color = (0, 255, 0) if self.base_hp > 3 else (255, 0, 0)
        hp_surf = font.render(f"HP: {max(0, self.base_hp)}", True, hp_color)
        surface.blit(hp_surf, (360, WINDOW_HEIGHT - UI_HEIGHT + 30))

        wave_surf = font.render(f"Fala: {self.current_wave_idx}/{len(self.waves)}", True, (255, 255, 255))
        surface.blit(wave_surf, (450, WINDOW_HEIGHT - UI_HEIGHT + 30))

        if self.game_over:
            self._draw_overlay(surface, "GAME OVER", (255, 0, 0))
        elif self.wave_completed:
            self._draw_overlay(surface, "WYGRANA!", (0, 255, 0))

    def _draw_overlay(self, surface, text, color):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(220)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        font = pygame.font.SysFont(None, 80)
        text_surf = font.render(text, True, color)
        surface.blit(text_surf, text_surf.get_rect(center=(WINDOW_WIDTH // 2, 50)))

        if self.analytics_generated:
            chart_path = os.path.join("assets", "match_analytics.png")
            if os.path.exists(chart_path):
                try:
                    chart_img = pygame.image.load(chart_path)

                    # --- NOWE: Dynamiczne i gładkie skalowanie wykresu ---
                    # Wykres zawsze zajmie 85% szerokości i 70% wysokości wewnętrznego okna
                    chart_w = int(WINDOW_WIDTH * 0.85)
                    chart_h = int(WINDOW_HEIGHT * 0.70)
                    chart_img = pygame.transform.smoothscale(chart_img, (chart_w, chart_h))

                    chart_rect = chart_img.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 10))

                    border_rect = chart_rect.copy()
                    border_rect.inflate_ip(6, 6)
                    pygame.draw.rect(surface, (255, 255, 255), border_rect, border_radius=4)

                    surface.blit(chart_img, chart_rect)
                except Exception as e:
                    print(f"[BŁĄD] Nie udało się wyświetlić wykresu w grze: {e}")

        sub_font = pygame.font.SysFont(None, 40)
        sub_surf = sub_font.render("Kliknij lewy przycisk myszy, aby wrócić do Menu", True, (255, 255, 255))
        surface.blit(sub_surf, sub_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 35)))