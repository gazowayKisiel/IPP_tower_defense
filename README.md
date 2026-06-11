# Tower Defense 🏰🛡️

Projekt zrealizowany w ramach przedmiotu Indywidualny Projekt Programistyczny (IPP). Jest to w pełni funkcjonalna gra strategiczna czasu rzeczywistego (RTS) typu Tower Defense, poszerzona o autorski edytor poziomów oraz zaawansowany system analityki pomeczowej.

---

## 🎯 Zasady Gry

Głównym celem gracza jest obrona bazy przed nadciągającymi falami wrogów. 
1. **Rozgrywka:** Przeciwnicy poruszają się wzdłuż zdefiniowanej ścieżki. Gracz musi powstrzymać ich, budując wieże obronne na dostępnych, zielonych polach (trawie).
2. **Ekonomia:** Każdy pokonany przeciwnik nagradza gracza złotem. Zarobione fundusze należy strategicznie inwestować w kolejne wieże (np. tanie szybkostrzelne lub drogie snajperskie).
3. **Zarządzanie wieżami:** Każda wieża może mieć przypisany indywidualny priorytet celowania (np. atakowanie wroga z największą ilością HP, wroga będącego najbliżej wieży lub tego, który zaszedł najdalej na ścieżce).
4. **Warunki końca gry:** Gra kończy się zwycięstwem po odparciu wszystkich fal wrogów. Jeśli wrogowie przedrą się przez obronę i punkty życia bazy (HP) spadną do zera, następuje przegrana (Game Over).

## 🗺️ Działanie Edytora Map

Gra posiada wbudowany edytor, który pozwala graczom na projektowanie i testowanie własnych plansz.
1. **Rysowanie ścieżki:** Z lewego panelu wybierz narzędzie "Ścieżka" i klikaj na mapie, aby wyznaczyć trasę dla wrogów. System korzysta z mechaniki Drag & Drop (możesz przesuwać postawione punkty trzymając lewy przycisk myszy).
2. **Przeszkody:** Użyj narzędzia "Głaz", aby zablokować wybrane kafelki. Gracz nie będzie mógł na nich stawiać wież w trakcie gry.
3. **Walidacja:** Zanim zapiszesz mapę, kliknij "WALIDUJ". Wbudowany algorytm (BFS) sprawdzi, czy ścieżka jest ciągła i czy nie przecina się z postawionymi przeszkodami.
4. **Zapis:** Poprawną mapę zapisujesz klikając "ZAPISZ". Zostanie ona wyeksportowana do pliku JSON w folderze `assets` i będzie natychmiast dostępna do wyboru w Głównym Menu gry.

---

## 🌟 Główne Technologie i Funkcjonalności

* **Silnik Walki i Predictive Aiming:** Wieże obronne wykorzystują zaawansowane układy równań i trygonometrię do obliczania wektora ruchu przeciwnika. Lufy dynamicznie śledzą cel i strzelają wyprzedzająco w punkt przyszłego spotkania pocisku z wrogiem.
* **Data-Driven Design:** Mapy, statystyki jednostek oraz konfiguracje fal wrogów i poziomów trudności (łatwy, średni, trudny) są wczytywane z zewnętrznych plików `JSON`.
* **Moduł Analityczny (Dashboard):** Po zakończeniu meczu gra w tle przetwarza logi (zarobki, wydatki, punkty życia, los wrogów) i za pomocą biblioteki `matplotlib` generuje 4-panelowy raport graficzny, wyświetlany bezpośrednio na ekranie końcowym.
* **Wzorzec State Pattern:** Elastyczne i bezkolizyjne zarządzanie przejściami między menu głównym, edytorem, a rozgrywką.

---

## 🛠️ Wymagania i instalacja

Projekt został napisany w języku **Python 3.10+**. Do działania wymaga instalacji dwóch zewnętrznych bibliotek: `pygame` (do renderowania silnika 2D) oraz `matplotlib` (do generowania wykresów analitycznych).

1. Sklonuj repozytorium na swój dysk lub pobierz pliki projektu.
2. Otwórz terminal (konsolę) w głównym folderze projektu.
3. Zainstaluj wymagane pakiety wpisując komendę:
   ```bash
   pip install pygame matplotlib

   🚀 Jak uruchomić grę?
Gdy upewnisz się, że masz zainstalowane wszystkie biblioteki, po prostu uruchom główny plik skryptu z poziomu terminala:

Bash
python main.py
Gra uruchomi się domyślnie w oknie. Możesz w dowolnym momencie wcisnąć F11, aby przejść do trybu pełnoekranowego.

🎮 Skróty i Sterowanie
Globalne:

F11 - Włącz/wyłącz tryb pełnoekranowy (Fullscreen ze skalowaniem zachowującym proporcje)

Lewy Przycisk Myszy (LPM) - Nawigacja po menu i interfejsie

Tryb Rozgrywki:

LPM na puste pole (trawę) - Zbuduj wybraną z dolnego menu wieżę (jeśli masz wystarczająco złota)

LPM na zbudowaną wieżę - Przełącz priorytet celowania wieży (PIERWSZY / MAX HP / BLISKO)

Edytor Map:

LPM - Postaw nowy punkt ścieżki / Pomaluj kafelek przeszkodą

Przytrzymanie LPM na punkcie ścieżki - Przesuń istniejący punkt w inne miejsce

Prawy Przycisk Myszy (PPM) na punkt ścieżki - Usuń wybrany punkt ze ścieżki

👨‍💻 Autor
Mateusz Kłusek
