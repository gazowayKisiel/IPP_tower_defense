import pygame
import sys
from config import *
from states.menu_state import MenuState


class Game:
    def __init__(self):
        pygame.init()
        # Używamy flagi SCALED - to sekretny składnik! Gra skaluje się do monitora bez psucia logiki.
        self.flags = pygame.SCALED
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), self.flags)
        pygame.display.set_caption("Tower Defense: Bio-Defense")
        self.clock = pygame.time.Clock()
        self.running = True

        # Zmienna pilnująca, czy jesteśmy w trybie pełnoekranowym
        self.is_fullscreen = False

        self.current_state = MenuState(self)

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                # --- NOWE: Przełączanie pełnego ekranu klawiszem F11 ---
                if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                    self.is_fullscreen = not self.is_fullscreen
                    if self.is_fullscreen:
                        # Włączamy Fullscreen (razem z zachowaniem skalowania)
                        pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
                    else:
                        # Wracamy do okienka
                        pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SCALED)

                # Przekazujemy zdarzenia dalej (np. kliknięcia myszką do gry/menu)
                self.current_state.handle_events(event)

            self.current_state.update(dt)
            self.current_state.draw(self.screen)
            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()