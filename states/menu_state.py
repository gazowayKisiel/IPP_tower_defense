import pygame
import sys
from config import *
from states.base_state import BaseState
from states.editor_state import EditorState
from states.game_state import GameState
from utils.map_manager import get_map_files


class Button:
    def __init__(self, x, y, width, height, text, action):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.font = pygame.font.SysFont(None, 36)

    def draw(self, surface):
        pygame.draw.rect(surface, (100, 100, 100), self.rect, border_radius=10)
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 2, border_radius=10)
        text_surf = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


class MenuState(BaseState):
    def __init__(self, state_manager):
        super().__init__(state_manager)

        center_x = WINDOW_WIDTH // 2 - 100
        self.buttons = [
            Button(center_x, 200, 200, 50, "GRAJ", "PLAY"),
            Button(center_x, 280, 200, 50, "EDYTOR MAP", "EDITOR"),
            Button(center_x, 360, 200, 50, "WYJŚCIE", "QUIT")
        ]
        self.title_font = pygame.font.SysFont(None, 64)

        # Rozbudowany system nakładek (Raport 4)
        self.overlay_mode = None  # Może być: None, "SELECT_MAP", "SELECT_DIFFICULTY"
        self.selected_map = ""  # Tu zapamiętam mapę przed wyborem trudności
        self.file_buttons = []
        self.diff_buttons = []
        self.font = pygame.font.SysFont(None, 36)

    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            # KROK 1: Gracz jest w menu wyboru MAPY
            if self.overlay_mode == "SELECT_MAP":
                for btn in self.file_buttons:
                    if btn.is_clicked(event.pos):
                        self.selected_map = btn.action  # Zapamiętuję mapę

                        # Przechodzę do Kroku 2 (Wybór trudności)
                        self.overlay_mode = "SELECT_DIFFICULTY"
                        cx = WINDOW_WIDTH // 2 - 100
                        self.diff_buttons = [
                            Button(cx, 220, 200, 45, "ŁATWY", "waves/easy.json"),
                            Button(cx, 280, 200, 45, "ŚREDNI", "waves/medium.json"),
                            Button(cx, 340, 200, 45, "TRUDNY", "waves/hard.json")
                        ]
                        return

                self.overlay_mode = None  # Kliknięcie obok zamyka pop-up
                return

            # KROK 2: Gracz jest w menu wyboru TRUDNOŚCI
            elif self.overlay_mode == "SELECT_DIFFICULTY":
                for btn in self.diff_buttons:
                    if btn.is_clicked(event.pos):
                        # Odpalam grę przekazując zapamiętaną mapę ORAZ plik fal!
                        self.state_manager.current_state = GameState(self.state_manager, self.selected_map, btn.action)
                        return

                self.overlay_mode = None
                return

            # EKRAN GŁÓWNY MENU
            for btn in self.buttons:
                if btn.is_clicked(event.pos):
                    if btn.action == "PLAY":
                        self.overlay_mode = "SELECT_MAP"
                        self.file_buttons = []
                        files = get_map_files()
                        for i, f_name in enumerate(files):
                            self.file_buttons.append(
                                Button(WINDOW_WIDTH // 2 - 100, 150 + (i * 60), 200, 40, f_name, f_name)
                            )
                    elif btn.action == "EDITOR":
                        self.state_manager.current_state = EditorState(self.state_manager)
                    elif btn.action == "QUIT":
                        pygame.quit()
                        sys.exit()

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill((20, 20, 30))

        title_surf = self.title_font.render("Tower Defense", True, (0, 255, 100))
        title_rect = title_surf.get_rect(center=(WINDOW_WIDTH // 2, 100))
        surface.blit(title_surf, title_rect)

        for btn in self.buttons:
            btn.draw(surface)

        # Rysowanie nakładki wyboru MAPY
        if self.overlay_mode == "SELECT_MAP":
            self._draw_dark_background(surface)
            prompt_surf = self.font.render("Krok 1: Wybierz mapę do gry:", True, (255, 255, 255))
            surface.blit(prompt_surf, prompt_surf.get_rect(center=(WINDOW_WIDTH // 2, 80)))

            if not self.file_buttons:
                err_surf = self.font.render("Brak map! Stwórz jakąś w Edytorze.", True, (255, 100, 100))
                surface.blit(err_surf, err_surf.get_rect(center=(WINDOW_WIDTH // 2, 200)))
            else:
                for btn in self.file_buttons:
                    btn.draw(surface)

        # Rysowanie nakładki wyboru TRUDNOŚCI
        elif self.overlay_mode == "SELECT_DIFFICULTY":
            self._draw_dark_background(surface)
            prompt_surf = self.font.render("Krok 2: Wybierz poziom trudności:", True, (255, 255, 255))
            surface.blit(prompt_surf, prompt_surf.get_rect(center=(WINDOW_WIDTH // 2, 140)))

            for btn in self.diff_buttons:
                btn.draw(surface)

    def _draw_dark_background(self, surface):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(210)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))