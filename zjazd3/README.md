# Zadanie 3 — System rekomendacji filmów

## O projekcie

Program proponuje filmy i seriale na podstawie ocen użytkowników zapisanych w pliku `dataset.csv`. 
Jako podobieństwo użytkowników wykorzystuje odległość euklidesową obliczoną z ocen wspólnie oglądanych tytułów.

Po wyborze użytkownika program:

- sortuje pozostałych użytkowników według podobieństwa,
- rekomenduje pięć dotychczas nieocenionych przez niego tytułów o najwyższych ocenach,
- wyświetla pięć tytułów, które najlepiej odradzić.

## Demo

![Demo programu](demo.gif)

![Demo programu - 3 rekomendacje](demo-3rekomendacje.gif)

## Przygotowanie projektu

Potrzebny jest Python 3.10 lub nowszy oraz NumPy.

1. Przejdź do folderu projektu:

   ```bash
   cd zjazd3
   ```

2. Utwórz środowisko wirtualne:

   ```bash
   python -m venv .venv
   ```
3. Aktywuj środowisko.

   Windows (PowerShell):

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   Linux i macOS:

   ```bash
   source .venv/bin/activate
   ```

4. Zainstaluj NumPy:

   ```bash
   python -m pip install numpy
   ```

## Uruchomienie

Uruchom program z folderu `src`, aby plik `dataset.csv` został odnaleziony poprawnie:

```bash
cd src
python main.py
```

Na liście zostanie wyświetlony numer oraz nazwa użytkownika. Wprowadź numer użytkownika, aby otrzymać rekomendacje.

## Struktura projektu

- `src/main.py` — wczytywanie danych, porównanie użytkowników i generowanie rekomendacji,
- `src/dataset.csv` — dane testowe z nazwami użytkowników, tytułami i ocenami,
- `demo.gif` — demonstracja działania programu.
