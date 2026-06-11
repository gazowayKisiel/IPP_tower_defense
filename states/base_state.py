# states/base_state.py

class BaseState:
    def __init__(self, state_manager):
        self.state_manager = state_manager  # Odniesienie do głównego menedżera (klasy Game)

    def handle_events(self, event):
        # Tutaj będzie wyłapywać kliknięcia myszką i klawiaturą
        pass

    def update(self, dt):
        # Tutaj będzie logika np. ruch przeciwników (w tym raporcie puste)
        pass

    def draw(self, surface):
        # Tutaj rysuje wszystko na ekranie
        pass