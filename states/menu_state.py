import pygame
import sys
from config import *
from states.base_state import BaseState
from states.editor_state import EditorState
from states.game_state import GameState
from utils.map_manager import get_map_files  # dodany import!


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

        # logika nakładki wyboru mapy
        self.overlay_mode = False
        self.file_buttons = []
        self.font = pygame.font.SysFont(None, 36)

    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            # jeśli jestem w trybie wybierania mapy
            if self.overlay_mode:
                for btn in self.file_buttons:
                    if btn.is_clicked(event.pos):
                        # przekazuję nazwę wybranej mapy do GameState!
                        self.state_manager.current_state = GameState(self.state_manager, btn.action)
                        return

                self.overlay_mode = False  # kliknięcie w tło anuluje
                return

            # normalne menu
            for btn in self.buttons:
                if btn.is_clicked(event.pos):
                    if btn.action == "PLAY":
                        self.overlay_mode = True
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

        # rysuję nakładkę wyboru mapy na wierzchu
        if self.overlay_mode:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((0, 0, 0))
            surface.blit(overlay, (0, 0))

            prompt_surf = self.font.render("Wybierz mapę do gry (kliknij w tło by anulować):", True, (255, 255, 255))
            surface.blit(prompt_surf, prompt_surf.get_rect(center=(WINDOW_WIDTH // 2, 80)))

            if not self.file_buttons:
                err_surf = self.font.render("Brak map! Stwórz jakąś w Edytorze.", True, (255, 100, 100))
                surface.blit(err_surf, err_surf.get_rect(center=(WINDOW_WIDTH // 2, 200)))
            else:
                for btn in self.file_buttons:
                    btn.draw(surface)