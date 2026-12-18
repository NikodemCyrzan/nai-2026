# Zadanie 5. Sieci neuronowe

## O projekcie

Klasyfikacja z użyciem sieci neuronowych (Keras na backendzie PyTorch, uczenie na GPU NVIDIA przez CUDA).

Autorzy: Nikodem Cyrzan (s30161), Stanislas Hinsinger (s30291).

| Punkt | Opis | Wyniki |
|---|---|---|
| 1 | Sieć neuronowa na zbiorze z zadania 4 i porównanie z drzewem decyzyjnym i SVM | [log](results/sleep_output.txt) |
| 2 | Rozpoznawanie zwierząt (CIFAR10), **macierz pomyłek** | [log](results/cifar10_output.txt) |
| 3 | Rozpoznawanie ubrań (Fashion-MNIST), **dwa rozmiary sieci** | [log](results/fashion_mnist_output.txt) |
| 4 | Własny przypadek użycia: nazwa koloru z RGB | [log](results/colors_output.txt) |

Wszystkie dane do uczenia są w `data/datasets/`.

## Punkt 1. Sleep Health and Lifestyle: sieć neuronowa a drzewo i SVM

### Zbiór danych

[Sleep Health and Lifestyle (10000 osób)](https://www.kaggle.com/datasets/vedauv/sleep-health-and-lifestyle-10000-people):
przewidywanie `sleep_disorder` (0/1), 10000 wierszy, 30 cech po kodowaniu one-hot.
Plik CSV, parser, drzewo decyzyjne, SVM i metryki zostały przeniesione z `zjazd4` (projekt jest samodzielny).
Podział 80/20 używa tego samego ziarna co w zadaniu 4, więc sieć uczy się na dokładnie tych samych danych
co modele z poprzedniego zadania. Klasy są w proporcji 75/25.

### Sieć

`models/dense_network.py`, klasa `DenseNetwork` (ten sam interfejs `fit` / `predict` / `score` co drzewo i SVM):

```text
Normalization (standaryzacja cech) -> Dense(32, ReLU) -> Dropout(0.2) -> Dense(16, ReLU) -> Dropout(0.2) -> Dense(1, sigmoid)
```

- funkcja straty: binary cross-entropy, optymalizator Adam (lr = 0.001), batch 32,
- 10% zbioru uczącego to zbiór walidacyjny; early stopping na `val_loss` (cierpliwość 10 epok)
  przywraca wagi z najlepszej epoki,
- próg decyzyjny 0.5.

### Wyniki

![Przebieg uczenia](results/sleep_training.png)

Zbiór testowy (2000 wierszy). Drzewo (scikit-learn) i SVM to najlepsze konfiguracje z zadania 4,
uczone ponownie na tym samym podziale:

| Model | Train acc | Test acc | Precision | Recall | F1 |
|---|---|---|---|---|---|
| Decision tree (gini, max_depth=5) | 0.840 | 0.840 | 0.745 | 0.545 | 0.630 |
| SVM (linear, C=1) | 0.833 | 0.852 | 0.784 | 0.561 | 0.654 |
| SVM (rbf, gamma=0.05) | 0.886 | 0.841 | 0.783 | 0.499 | 0.610 |
| Neural network (32-16) | 0.844 | 0.849 | 0.782 | 0.547 | 0.644 |

### Wnioski

- Sieć neuronowa jest lepsza od drzewa decyzyjnego (accuracy 0.849 vs 0.840, F1 0.644 vs 0.630)
  i od SVM z kernelem RBF, ale minimalnie słabsza od liniowego SVM (0.852, F1 0.654).
  Różnice rzędu 1 punktu przy 2000 wierszach testowych są jednak blisko szumu.
- Wynik liniowego SVM i to, że sieć szybko przestaje się poprawiać, sugerują, że zależność w tych danych
  jest prawie liniowa, a dodatkowa nieliniowość sieci niewiele daje.
- Wykres pokazuje przeuczanie: strata ucząca dalej spada, a walidacyjna po kilkunastu epokach stoi w miejscu.
  Early stopping zatrzymał uczenie po 23 epokach i przywrócił wagi z epoki 13.
- Podobnie jak w zadaniu 4 wszystkie modele mają niski recall dla klasy z zaburzeniem snu (ok. 0.55):
  sieć pomija 226 z 499 osób z zaburzeniem.

## Punkt 2. Rozpoznawanie zwierząt (CIFAR10)

### Zbiór danych

[CIFAR10](https://www.cs.toronto.edu/~kriz/cifar.html) (pliki w `data/datasets/cifar-10-batches-py/`): kolorowe zdjęcia 32x32. Zostawiamy tylko 6 klas zwierząt
(bird, cat, deer, dog, frog, horse), pomijając pojazdy: 30000 zdjęć uczących i 6000 testowych (po równo w klasach).

### Sieć

`models/conv_network.py`, klasa `ConvNetwork`, sieć konwolucyjna (ok. 1.65 mln parametrów):

```text
Rescaling(1/255) -> RandomFlip + RandomShift (augmentacja, tylko przy uczeniu)
-> 3 bloki [Conv(3x3) + BatchNorm, Conv(3x3) + BatchNorm, MaxPool, Dropout(0.3)] z 32, 64 i 128 filtrami
-> Flatten -> Dense(128, ReLU) -> Dropout(0.5) -> Dense(6, softmax)
```

- funkcja straty: categorical cross-entropy, Adam (lr = 0.001, zmniejszany o połowę, gdy `val_loss` stoi 3 epoki), batch 64,
- augmentacja: losowe odbicie w poziomie i przesunięcie o maks. 3 piksele, aby sieć nie zapamiętywała zdjęć,
- early stopping na `val_loss` (cierpliwość 8 epok), maks. 60 epok.

### Wyniki

Test accuracy: **0.873** (train 0.927).

![Przebieg uczenia](results/cifar10_training.png)

Macierz pomyłek (zbiór testowy, 1000 zdjęć w każdej klasie):

![Macierz pomyłek](results/cifar10_confusion_matrix.png)

| Klasa | Precision | Recall | F1 |
|---|---|---|---|
| bird | 0.886 | 0.852 | 0.869 |
| cat | 0.831 | 0.752 | 0.790 |
| deer | 0.875 | 0.907 | 0.891 |
| dog | 0.838 | 0.842 | 0.840 |
| frog | 0.878 | 0.947 | 0.911 |
| horse | 0.922 | 0.935 | 0.929 |

Przykładowe zdjęcia testowe (zielony: dobrze, czerwony: błąd):

![Przykłady](results/cifar10_examples.png)

### Wnioski

- Najczęstsza pomyłka to kot i pies: 98 kotów rozpoznanych jako psy i 79 psów jako koty. Na zdjęciach 32x32
  oba gatunki mają podobny kształt, sierść i tło (dom), więc to oczekiwany błąd. Kot ma najniższy recall (0.75).
- Najłatwiejsze są koń i żaba (F1 ok. 0.92): mają charakterystyczny kształt lub kolor i tło (trawa, woda).
- Sieć uczyła się wszystkie 60 epok i wciąż powoli się poprawiała. Dzięki augmentacji i dropoutowi
  różnica między train (0.927) a test (0.873) jest niewielka.

## Punkt 3. Rozpoznawanie ubrań (Fashion-MNIST), mała i duża sieć

### Zbiór danych

[Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) (pliki w `data/datasets/fashion-mnist/`):
zdjęcia 28x28 w skali szarości, 10 klas (T-shirt/top, Trouser, Pullover, Dress, Coat, Sandal, Shirt, Sneaker,
Bag, Ankle boot), 60000 uczących i 10000 testowych.

### Dwa rozmiary sieci

Ta sama `ConvNetwork` w dwóch rozmiarach, uczona tak samo (maks. 40 epok, batch 64, augmentacja jak w punkcie 2):

| Sieć | Budowa | Parametry | Epoki | Czas uczenia (RTX 5090) | Train acc | Test acc |
|---|---|---|---|---|---|---|
| mała | 2 bloki po 1 konwolucji (16, 32 filtry), Dense(64) | 106 058 | 40 | 7.0 min | 0.899 | 0.892 |
| duża | 3 bloki po 2 konwolucje (32, 64, 128 filtrów), Dense(256) | 585 962 | 40 | 8.5 min | 0.953 | **0.936** |

![Przebieg uczenia obu sieci](results/fashion_mnist_training.png)

Przykłady dla dużej sieci:

![Przykłady](results/fashion_mnist_examples.png)

### Wnioski

- Duża sieć jest o 4 punkty lepsza (0.936 vs 0.892) przy 5.5 razy większej liczbie parametrów i ok. 1.2 razy
  dłuższym uczeniu. Od pierwszej epoki ma niższą stratę walidacyjną, czyli lepiej wykorzystuje dane.
- Mała sieć nie ma za dużej pojemności: jej accuracy na zbiorze uczącym jest niska. Większa sieć mogła nauczyć się
  bardziej szczegółowych cech (np. kołnierzyk, guziki), co widać po klasie Shirt (F1 0.68 dla małej, 0.80 dla dużej).
- Accuracy walidacyjna jest wyższa niż ucząca, bo przy uczeniu działa dropout i augmentacja, a przy walidacji nie.
- Najtrudniejsza klasa to Shirt, bo ma podobny kształt do T-shirt/top, Coat i Pullover. Spodnie, torby i sandały są rozpoznawane prawie bezbłędnie (F1 ok. 0.99).
- Obie sieci doszły do limitu 40 epok i wciąż się poprawiały, więc dłuższe uczenie dałoby jeszcze trochę lepsze wyniki.

## Punkt 4. Nazywanie koloru

### Problem

Mając kolor RGB zapisany jako 3 liczby 0-255 lub szesnastkowo, sieć ma podać jego nazwę z listy podstawowych kolorów:
black, white, gray, red, orange, yellow, green, blue, purple, pink, brown.
Po uczeniu można wpisać własny kolor i zobaczyć odpowiedź sieci, np. `255 128 0` albo `#ff8000`.

### Dane

`data/datasets/colors.csv`, 20000 losowych kolorów RGB, generowane przez `data/generate_colors.py`.
Nazwę nadają proste reguły na odcieniu, nasyceniu i jasności (HSV). Sieć tych reguł nie widzi: dostaje tylko
R, G, B i nazwę, a granice między nazwami musi wyuczyć się sama. Ponieważ kolory są losowane równomiernie z RGB,
nazw nie jest po równo: dużo jest zielonych i niebieskich (5404 i 4873), mało czarnych, białych i szarych (160-277).

### Sieć

`DenseNetwork` jak w punkcie 1, ale z 11 wyjściami softmax: Dense(64) -> Dense(64) -> Dense(11), dropout 0.1.

### Wyniki

Test accuracy: **0.990** (4000 kolorów). Najsłabsze są rzadkie klasy: white (F1 0.91) i gray (F1 0.91).

Mapa: kolory przy pełnym nasyceniu (górny wiersz) i pełnej jasności (dolny wiersz) oraz nazwa wybrana przez sieć:

![Mapa nazw kolorów](results/colors_map.png)

### Wnioski

- Prosta sieć z dwiema warstwami ukrytymi odtwarza granice między nazwami prawie bezbłędnie. Błędy zdarzają się
  tylko tuż przy granicach, np. szary obok białego albo brązowy obok pomarańczowego.
- Mapa pokazuje, że sieć nauczyła się także nieoczywistych reguł: ciemny pomarańczowy to brąz, a jasny,
  mało nasycony czerwony to róż.
- Kolory spoza listy sieć przypisuje do najbliższej podstawowej nazwy, tak jak zrobiłby to człowiek
  (maroon jako brązowy, beige jako biały). Przy kolorach na granicy (salmon, coral) jest mniej pewna.

## Przygotowanie projektu

Potrzebny jest Python 3.10 lub nowszy. `requirements.txt` instaluje PyTorch z CUDA 13.0 (karty NVIDIA);
bez karty graficznej wszystko działa na CPU, tylko wolniej.

1. Przejdź do folderu `zjazd5`, utwórz i aktywuj środowisko wirtualne:

   ```bash
   cd zjazd5
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. Zainstaluj zależności i wróć do katalogu głównego repozytorium, aby uruchamiać skrypty jako moduły:

   ```bash
   pip install -r requirements.txt
   cd ..
   ```

## Uruchomienie

Z katalogu głównego repozytorium:

```bash
python -m zjazd5.scripts.sleep          # punkt 1: sieć vs drzewo i SVM, zapisuje zjazd5/results/sleep_*
python -m zjazd5.scripts.cifar10        # punkt 2: zwierzęta z CIFAR10, zapisuje zjazd5/results/cifar10_*
python -m zjazd5.scripts.fashion_mnist  # punkt 3: mała i duża sieć na Fashion-MNIST, zapisuje zjazd5/results/fashion_mnist_*
python -m zjazd5.scripts.colors         # punkt 4: nazwy kolorów, na koniec można wpisywać własne kolory
```
