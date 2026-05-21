import pygame
from config import *
from states.base_state import BaseState
from utils.map_manager import save_map, load_map, get_map_files, delete_map
from utils.pathfinding import bfs_validate, check_path_collision


# --- klasa pomocnicza dla gui ---
class Button:
    def __init__(self, x, y, width, height, text, mode_value):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.mode_value = mode_value
        self.font = pygame.font.SysFont(None, 24)

    def draw(self, surface, current_mode):
        # podświetlam, jeśli mój tryb jest aktywny
        color = COLORS["BTN_ACTIVE"] if current_mode == self.mode_value else COLORS["BTN_NORMAL"]
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        pygame.draw.rect(surface, (0, 0, 0), self.rect, 2, border_radius=5)

        text_surf = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        # sprawdzam, czy kliknąłem myszką w hitbox
        return self.rect.collidepoint(pos)


# --- główny stan edytora ---
class EditorState(BaseState):
    def __init__(self, state_manager):
        super().__init__(state_manager)
        self.grid = [[TILE_GRASS for _ in range(COLS)] for _ in range(ROWS)]
        self.path_points = []
        self.current_mode = "PATH"
        self.status_message = "gotowy"

        # system nakładek na ekran (pop-upy)
        self.overlay_mode = None  # może być: None, "SAVE_MENU", "LOAD_MENU", "DELETE_MENU"
        self.input_text = ""
        self.file_buttons = []

        # przyciski narzędzi na dolnym panelu
        y_pos = WINDOW_HEIGHT - UI_HEIGHT + 20
        self.buttons = [
            Button(10, y_pos, 85, 40, "Ścieżka", "PATH"),
            Button(105, y_pos, 85, 40, "Głaz", "OBSTACLE"),
            Button(200, y_pos, 85, 40, "Gumka", "GRASS"),
            Button(295, y_pos, 85, 40, "Cofnij", "UNDO"),
            Button(390, y_pos, 85, 40, "ZAPISZ", "SAVE"),
            Button(485, y_pos, 85, 40, "WCZYTAJ", "LOAD"),
            Button(580, y_pos, 85, 40, "USUŃ", "DELETE"),
            Button(675, y_pos, 115, 40, "WALIDUJ", "VALIDATE")
        ]

        # dodaję przycisk powrotu do menu na samej górze
        self.menu_btn = Button(WINDOW_WIDTH - 90, 10, 80, 30, "MENU", "MENU")

    def handle_events(self, event):
        # 1. jeśli mam otwarty pop-up zapisu mapy
        if self.overlay_mode == "SAVE_MENU":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and len(self.input_text) > 0:
                    save_map(self.grid, self.path_points, self.input_text)
                    self.status_message = f"zapisano: {self.input_text}.json"
                    self.overlay_mode = None
                elif event.key == pygame.K_ESCAPE:
                    self.overlay_mode = None
                elif event.key == pygame.K_BACKSPACE:
                    self.input_text = self.input_text[:-1]
                else:
                    if len(self.input_text) < 15 and event.unicode.isprintable():
                        self.input_text += event.unicode
            return

        # 2. jeśli mam otwarty pop-up wczytywania ALBO usuwania mapy
        if self.overlay_mode in ["LOAD_MENU", "DELETE_MENU"]:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                for btn in self.file_buttons:
                    if btn.is_clicked(mouse_pos):
                        # sprawdzam, w którym menu aktualnie jestem
                        if self.overlay_mode == "LOAD_MENU":
                            l_grid, l_path = load_map(btn.mode_value)
                            if l_grid is not None:
                                self.grid = l_grid
                                self.path_points = l_path
                                self.status_message = f"wczytano: {btn.mode_value}"

                        elif self.overlay_mode == "DELETE_MENU":
                            # usuwam plik na dobre
                            if delete_map(btn.mode_value):
                                self.status_message = f"usunięto: {btn.mode_value}"

                        self.overlay_mode = None
                        return

                # kliknięcie w puste tło zamyka menu
                self.overlay_mode = None
            return

        # 3. normalny tryb edytora (bez pop-upów)
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_pos = pygame.mouse.get_pos()

                # sprawdzam przycisk powrotu do menu na górze
                if self.menu_btn.is_clicked(mouse_pos):
                    from states.menu_state import MenuState
                    self.state_manager.current_state = MenuState(self.state_manager)
                    return

                # sprawdzam główne przyciski interfejsu na dole
                for btn in self.buttons:
                    if btn.is_clicked(mouse_pos):
                        if btn.mode_value == "UNDO":
                            if self.path_points:
                                self.path_points.pop()

                        elif btn.mode_value == "SAVE":
                            self.overlay_mode = "SAVE_MENU"
                            self.input_text = ""

                        elif btn.mode_value in ["LOAD", "DELETE"]:
                            # włączam listę plików do wczytania/usunięcia
                            self.overlay_mode = btn.mode_value + "_MENU"
                            self.file_buttons = []
                            files = get_map_files()
                            for i, f_name in enumerate(files):
                                self.file_buttons.append(
                                    Button(WINDOW_WIDTH // 2 - 100, 100 + (i * 50), 200, 40, f_name, f_name)
                                )

                        elif btn.mode_value == "VALIDATE":
                            if len(self.path_points) < 2:
                                self.status_message = "za mało punktów"
                            else:
                                # 1. sprawdzam topologię BFS-em
                                if bfs_validate(self.grid, self.path_points):
                                    # 2. sprawdzam przecinanie głazów (line sampling)
                                    if not check_path_collision(self.grid, self.path_points):
                                        self.status_message = "[OK] droga i wektory czyste!"
                                    else:
                                        self.status_message = "[BŁĄD] narysowałeś ścieżkę po głazie!"
                                else:
                                    self.status_message = "[BŁĄD] mapa odcięta murem!"
                        else:
                            self.current_mode = btn.mode_value

                        return  # przerywam sprawdzanie, żeby nie malować pod spodem

                # jeśli nie kliknąłem przycisku, maluję po siatce mapy
                mouse_x, mouse_y = mouse_pos
                if mouse_y < WINDOW_HEIGHT - UI_HEIGHT:
                    if self.current_mode == "PATH":
                        self.path_points.append((mouse_x, mouse_y))
                    else:
                        col = mouse_x // TILE_SIZE
                        row = mouse_y // TILE_SIZE
                        if 0 <= row < ROWS and 0 <= col < COLS:
                            if self.current_mode == "OBSTACLE":
                                self.grid[row][col] = TILE_OBSTACLE
                            elif self.current_mode == "GRASS":
                                self.grid[row][col] = TILE_GRASS

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill(COLORS["BG"])

        # rysuję kafelki trawy i głazów
        for row in range(ROWS):
            for col in range(COLS):
                tile_type = self.grid[row][col]
                color = COLORS[tile_type]
                rect = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                pygame.draw.rect(surface, color, rect)

        # rysuję cienkie linie siatki
        for row in range(ROWS + 1):
            pygame.draw.line(surface, COLORS["GRID_LINE"], (0, row * TILE_SIZE), (WINDOW_WIDTH, row * TILE_SIZE))
        for col in range(COLS + 1):
            pygame.draw.line(surface, COLORS["GRID_LINE"], (col * TILE_SIZE, 0),
                             (col * TILE_SIZE, (WINDOW_HEIGHT - UI_HEIGHT)))

        # rysuję narysowaną ścieżkę
        if len(self.path_points) > 1:
            pygame.draw.lines(surface, COLORS[TILE_PATH], False, self.path_points, 30)
        for point in self.path_points:
            pygame.draw.circle(surface, (255, 0, 0), point, 6)

        # panel narzędziowy na dole ekranu
        ui_rect = pygame.Rect(0, WINDOW_HEIGHT - UI_HEIGHT, WINDOW_WIDTH, UI_HEIGHT)
        pygame.draw.rect(surface, COLORS["UI_BG"], ui_rect)
        pygame.draw.line(surface, (255, 255, 255), (0, WINDOW_HEIGHT - UI_HEIGHT),
                         (WINDOW_WIDTH, WINDOW_HEIGHT - UI_HEIGHT), 2)

        # przyciski interfejsu
        for btn in self.buttons:
            btn.draw(surface, self.current_mode)

        # wypisuję wiadomości dla użytkownika nad panelem
        font = pygame.font.SysFont(None, 24)
        msg_surf = font.render(self.status_message, True, (255, 255, 0))
        surface.blit(msg_surf, (10, WINDOW_HEIGHT - UI_HEIGHT - 25))

        # rysuję przycisk wyjścia do menu na samej górze
        self.menu_btn.draw(surface, None)

        # --- nakładki (pop-upy) na wierzchu ---
        if self.overlay_mode:
            # półprzezroczyste czarne tło
            overlay_bg = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay_bg.set_alpha(180)
            overlay_bg.fill((0, 0, 0))
            surface.blit(overlay_bg, (0, 0))

            if self.overlay_mode == "SAVE_MENU":
                prompt_surf = font.render("podaj nazwę mapy i wciśnij ENTER (ESC by anulować):", True, (255, 255, 255))
                surface.blit(prompt_surf, (WINDOW_WIDTH // 2 - 200, WINDOW_HEIGHT // 2 - 50))

                input_rect = pygame.Rect(WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 - 10, 300, 40)
                pygame.draw.rect(surface, (50, 50, 50), input_rect)
                pygame.draw.rect(surface, (255, 255, 255), input_rect, 2)

                text_surf = font.render(self.input_text + "_", True, (255, 255, 255))
                surface.blit(text_surf, (input_rect.x + 10, input_rect.y + 10))

            elif self.overlay_mode in ["LOAD_MENU", "DELETE_MENU"]:
                # komunikat zależny od trybu (na czerwono jak kasuję)
                prompt_text = "wybierz mapę do wczytania:" if self.overlay_mode == "LOAD_MENU" else "wybierz mapę do TRWAŁEGO USUNIĘCIA:"
                color = (255, 255, 255) if self.overlay_mode == "LOAD_MENU" else (255, 100, 100)

                prompt_surf = font.render(prompt_text, True, color)
                surface.blit(prompt_surf, (WINDOW_WIDTH // 2 - 180, 50))

                # wyświetlam wygenerowane guziki z listą plików
                for btn in self.file_buttons:
                    btn.draw(surface, None)