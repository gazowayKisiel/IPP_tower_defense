import json
import os

# tworzę folder na mapy, jeśli go jeszcze nie mam
os.makedirs("assets/maps", exist_ok=True)


def save_map(grid, path_points, filename):
    # dodaję rozszerzenie, jeśli gracz go nie wpisał
    if not filename.endswith('.json'):
        filename += '.json'

    filepath = os.path.join("assets/maps", filename)
    data = {"grid": grid, "path_points": path_points}

    with open(filepath, "w") as f:
        json.dump(data, f, indent=4)
    print(f"[ZAPIS] zapisałem mapę do: {filepath}")


def load_map(filename):
    filepath = os.path.join("assets/maps", filename)
    try:
        with open(filepath, "r") as f:
            data = json.load(f)
        print(f"[ODCZYT] wczytałem mapę: {filepath}")
        return data["grid"], data["path_points"]
    except FileNotFoundError:
        print("[BŁĄD] nie znalazłem pliku!")
        return None, None


def get_map_files():
    # przeszukuję folder i zwracam listę plików .json
    files = []
    for f in os.listdir("assets/maps"):
        if f.endswith(".json"):
            files.append(f)
    return files

def delete_map(filename):
    filepath = os.path.join("assets/maps", filename)
    try:
        os.remove(filepath)
        print(f"[USUWANIE] usunąłem plik: {filepath}")
        return True
    except FileNotFoundError:
        print("[BŁĄD] nie znalazłem pliku do usunięcia!")
        return False