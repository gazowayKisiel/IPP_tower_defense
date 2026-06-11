
# Tower Defense 🏰🛡️

Projekt zrealizowany w ramach przedmiotu Indywidualny Projekt Programistyczny (IPP). Jest to w pełni funkcjonalna gra strategiczna czasu rzeczywistego (RTS) typu Tower Defense, poszerzona o autorski edytor poziomów oraz zaawansowany system analityki pomeczowej.

## 🌟 Główne funkcjonalności

* **Wbudowany Edytor Map:** Intuicyjne narzędzie do projektowania własnych poziomów z mechaniką "Drag & Drop". Posiada zaimplementowany algorytm (BFS), który automatycznie waliduje ciągłość ścieżki i zapobiega tworzeniu niedrożnych map.
* **Silnik Walki i Predictive Aiming:** Wieże obronne wykorzystują zaawansowane układy równań i trygonometrię do obliczania wektora ruchu przeciwnika. Lufy dynamicznie śledzą cel i strzelają wyprzedzająco w punkt przyszłego spotkania pocisku z wrogiem.
* **Data-Driven Design:** Mapy, statystyki jednostek oraz konfiguracje fal wrogów i poziomów trudności (łatwy, średni, trudny) są wczytywane z zewnętrznych plików `JSON`.
* **Moduł Analityczny (Dashboard):** Po zakończeniu meczu gra w tle przetwarza logi (zarobki, wydatki, punkty życia, los wrogów) i za pomocą biblioteki `matplotlib` generuje 4-panelowy raport graficzny, wyświetlany bezpośrednio na ekranie końcowym.
* **Wzorzec State Pattern:** Elastyczne i bezkolizyjne zarządzanie przejściami między menu głównym, edytorem, a rozgrywką.

## 🛠️ Wymagania i instalacja

Projekt został napisany w języku **Python 3.10+**. Do działania wymaga instalacji dwóch zewnętrznych bibliotek: `pygame` (do renderowania silnika 2D) oraz `matplotlib` (do generowania wykresów analitycznych).

1. Sklonuj repozytorium na swój dysk.
2. Otwórz terminal w folderze projektu i zainstaluj wymagane pakiety:
   ```bash
   pip install pygame matplotlib
