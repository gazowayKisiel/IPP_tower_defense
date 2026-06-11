import math
from collections import deque
from config import TILE_SIZE, ROWS, COLS, TILE_OBSTACLE


def is_valid_cell(r, c, grid):
    # sprawdzam czy pole mieści się w ogóle na mapie i czy nie jest głazem
    return 0 <= r < ROWS and 0 <= c < COLS and grid[r][c] != TILE_OBSTACLE


def bfs_validate(grid, path_points):
    # sprawdzam czy mam punkt startu i mety
    if len(path_points) < 2:
        return False

    start_point = path_points[0]
    end_point = path_points[-1]

    # przeliczam piksele z kliknięć na indeksy mojej siatki
    start_c, start_r = int(start_point[0] // TILE_SIZE), int(start_point[1] // TILE_SIZE)
    end_c, end_r = int(end_point[0] // TILE_SIZE), int(end_point[1] // TILE_SIZE)

    # jeśli postawiłem start albo koniec na przeszkodzie - od razu fail
    if not is_valid_cell(start_r, start_c, grid) or not is_valid_cell(end_r, end_c, grid):
        return False

    # robię kolejkę i zbiór odwiedzonych pól dla mojego bfs-a
    queue = deque([(start_r, start_c)])
    visited = set()
    visited.add((start_r, start_c))

    # wektory ruchu: prawo, dół, lewo, góra
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    while queue:
        # wyciągam najstarszy element z kolejki
        r, c = queue.popleft()

        # sprawdzam czy dotarłem już do mety
        if r == end_r and c == end_c:
            return True

        # ide po sasiadach
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if is_valid_cell(nr, nc, grid) and (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append((nr, nc))  # dorzucam do sprawdzenia na później

        # sprawdziłem całą dostępną mapę i nie ma drogi
    return False


def check_path_collision(grid, path_points):
    # algorytm line sampling - sprawdzam każdy odcinek ścieżki
    for i in range(len(path_points) - 1):
        p1 = path_points[i]
        p2 = path_points[i + 1]

        # liczę dystans między dwoma punktami ścieżki (twierdzenie pitagorasa)
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        dist = math.hypot(dx, dy)

        if dist == 0:
            continue

        # decyduję, ile punktów na tej linii muszę sprawdzić (próbkowanie co 10 pikseli)
        steps = int(dist // 10) + 1

        for step in range(steps):
            # interpolacja liniowa - wyznaczam punkt leżący na linii
            t = step / steps
            cx = p1[0] + dx * t
            cy = p1[1] + dy * t

            # zamieniam współrzędne ekranu na konkretny kafel w siatce
            col = int(cx // TILE_SIZE)
            row = int(cy // TILE_SIZE)

            # sprawdzam, czy ten punkt linii dotyka głazu
            if 0 <= row < ROWS and 0 <= col < COLS:
                if grid[row][col] == TILE_OBSTACLE:
                    return True  # znalazłem kolizję! linia przecina głaz

    return False  # cała trasa jest czysta