# Zadanie 4. Drzewo decyzyjne i SVM

## O projekcie

Program uczy dwa klasyfikatory - drzewo decyzyjne (kryterium entropii lub Gini) oraz SVM
(kernel `linear`, `poly` lub `rbf`) - na wybranym zbiorze danych i wyświetla metryki jakości klasyfikacji:
accuracy, precision, recall, F1 oraz macierz pomyłek.

## Zbiory danych

| Zbiór | Źródło | Zadanie |
|---|---|---|
| Boston housing (ze [standardowych zbiorów ML](https://machinelearningmastery.com/standard-machine-learning-datasets/)) | https://raw.githubusercontent.com/jbrownlee/Datasets/master/housing.data | `MEDV` podzielone medianą: cena powyżej (1) lub poniżej (0) mediany. 506 wierszy, 13 cech |
| Sleep Health and Lifestyle (10000 osób) | https://www.kaggle.com/datasets/vedauv/sleep-health-and-lifestyle-10000-people | przewidywanie `sleep_disorder` (0/1). 10000 wierszy, 30 cech po kodowaniu one-hot |

Linki znajdują się również w `dataset_parser.py`. Kolumny tekstowe są kodowane one-hot,
podział na zbiór uczący i testowy to 80/20 (stałe ziarno losowania).

## Wizualizacja danych

Rzut PCA obu zbiorów na dwa wymiary:

![Wizualizacja danych](datasets_pca.png)

## Przygotowanie projektu

Potrzebny jest Python 3.10 lub nowszy.

1. Przejdź do folderu `zjazd4`:

   ```bash
   cd zjazd4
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

4. Zainstaluj zależności:

   ```bash
   pip install -r requirements.txt
   ```

## Uruchomienie

Wybór zbioru danych i metody z menu:

```bash
python main.py
```

albo przez argumenty. `--dataset` przyjmuje `housing` lub `sleep`, a `--method` przyjmuje `decision-tree-entropy`,
`decision-tree-gini`, `svm-linear`, `svm-poly` lub `svm-rbf`:

```bash
python main.py --dataset sleep --method svm-rbf
```

Pozostałe skrypty:

```bash
python visualize.py    # zapisuje datasets_pca.png
python examples.py     # klasyfikacja przykładowych danych wejściowych (wynik w examples_output.txt)
python experiments.py  # porównanie drzew i kerneli SVM (wynik w experiments_output.md)
```

## Struktura projektu

- `main.py` - wybór zbioru i metody, uczenie, wyświetlenie metryk,
- `dataset_parser.py` - wczytywanie CSV, kodowanie cech, podział uczący/testowy,
- `decision_tree.py` - drzewo decyzyjne (`criterion="entropy"` lub `"gini"`),
- `svm.py` - SVM (`SVC` ze scikit-learn ze standaryzacją cech),
- `metrics.py` - accuracy, precision, recall, F1, macierz pomyłek,
- `visualize.py` - wizualizacja danych (`datasets_pca.png`),
- `examples.py` - wywołanie klasyfikatorów na przykładowych danych (`examples_output.txt`),
- `experiments.py` - eksperymenty z głębokością drzewa i kernelami SVM (`experiments_output.md`),
- `datasets/` - pliki CSV.

## Entropia a Gini i głębokość drzewa

Zadanie odwołuje się do artykułu *Analysis of Depth of Entropy and GINI Index Based Decision Trees for Predicting Diabetes*.
Oba kryteria dają bardzo podobne wyniki (patrz `experiments_output.md`) i żadne nie jest konsekwentnie lepsze.
Większe znaczenie ma głębokość: przy głębokości 20 dokładność na zbiorze uczącym dochodzi do ok. 1.0,
a na testowym spada (sleep: ok. 0.84 dla głębokości 3-5 i ok. 0.76 dla 20), więc głębokie drzewa się przeuczają.
Najlepiej generalizują płytkie drzewa (3-5).

## Kernele SVM i ich wpływ na klasyfikację

Wyniki pochodzą z `experiments_output.md` (jeden losowy podział, więc różnice rzędu 1-2 punktów to szum,
a zbiór housing ma tylko 101 wierszy testowych).

- **Linear** (`C` = 0.01 / 1 / 100): praktycznie identyczne wyniki. Najlepszy SVM na zbiorze sleep
  (accuracy 0.852, F1 0.654), co sugeruje, że dane są bliskie liniowo separowalnym. Na housing również wypada dobrze (0.861).
- **Poly** (`degree` = 2 / 3 / 5, `gamma` = 0.1): gorszy od linear na obu zbiorach i niestabilny. Na sleep `degree=2` przewiduje
  prawie wyłącznie klasę większościową (recall 0.05), a `degree` 3 i 5 się przeuczają (train 0.94 / 1.00, test ok. 0.78).
- **RBF** (`gamma`, `C`): największy wpływ ma `gamma`.
  - Mała `gamma` (0.001) daje gładką granicę zbliżoną do liniowej: dobrze na sleep (0.844), słabiej na housing (0.792).
  - `gamma` = 0.05 to dobry kompromis (housing 0.851, sleep 0.841).
  - Duża `gamma` (1.0) zapamiętuje zbiór uczący (train 1.000 na sleep) i na sleep przewiduje tylko klasę większościową (test 0.750, F1 = 0).
  - Mała `C` (0.1) powoduje niedouczenie modelu (sleep recall 0.26, housing 0.782). Duża `C` (10) poprawia housing (0.871), ale pogarsza sleep (0.804) przez przeuczenie.
- **Wniosek:** najlepszy kernel zależy od zbioru. Linear jest najlepszy lub bliski najlepszemu na sleep, a RBF z umiarkowanym `C` na housing.
  Na sleep SVM jest lepszy od najlepszego drzewa (0.852 vs 0.836). Wszystkie modele mają niski recall dla klasy z zaburzeniem snu
  (klasy są w proporcji 75/25), więc sama accuracy jest tam myląca. Kernel i jego parametry należy dobierać na zbiorze walidacyjnym, a nie na jednym podziale.
