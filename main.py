import pygame
import sys
from config import *
from states.menu_state import MenuState

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Tower Defense: Bio-Defense")
        self.clock = pygame.time.Clock()
        self.running = True

        # zaczynamy od menu!
        self.current_state = MenuState(self)

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.current_state.handle_events(event)

            self.current_state.update(dt)
            self.current_state.draw(self.screen)
            pygame.display.flip()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    Game().run()