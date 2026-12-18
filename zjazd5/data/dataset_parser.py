"""Reads the datasets and splits them into train and test parts."""

import csv
import gzip
import pickle
from pathlib import Path

import numpy as np

DATASETS_DIR = Path(__file__).parent / "datasets"

# sleep: https://www.kaggle.com/datasets/vedauv/sleep-health-and-lifestyle-10000-people
SLEEP_FILE = "sleep_health_lifestyle_dataset.csv"
SLEEP_TARGET = "sleep_disorder"
SLEEP_DROPPED_COLUMNS = ["person_id"]
SLEEP_CLASS_NAMES = ("no sleep disorder", "sleep disorder")


def _to_float(value):
    """Turns text into a number, or None if it is not a number."""
    try:
        return float(value)
    except ValueError:
        return None


def load_csv(file_name, target_column, dropped_columns=()):
    """Reads a CSV file and returns the inputs, the labels and the column names. Text columns become columns of 0 and 1."""
    with open(DATASETS_DIR / file_name, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    feature_columns = [column for column in rows[0].keys() if column != target_column and column not in dropped_columns]
    feature_vectors, feature_names = [], []

    for column in feature_columns:
        raw_values = [row[column].strip() for row in rows]
        numeric_values = [_to_float(value) for value in raw_values]

        if all(value is not None for value in numeric_values):
            feature_vectors.append(numeric_values)
            feature_names.append(column)
        else:
            for category in sorted(set(raw_values)):
                feature_vectors.append([1.0 if value == category else 0.0 for value in raw_values])
                feature_names.append(f"{column}={category}")

    features = np.array(feature_vectors, dtype=float).T
    labels = np.array([int(float(row[target_column])) for row in rows])
    return features, labels, feature_names


def train_test_split(features, labels, test_size=0.2, seed=42):
    """Mixes the rows and splits them 80/20 into train and test parts."""
    random_generator = np.random.default_rng(seed)
    shuffled_indices = random_generator.permutation(len(labels))
    test_count = int(len(labels) * test_size)
    test_indices, train_indices = shuffled_indices[:test_count], shuffled_indices[test_count:]
    return features[train_indices], features[test_indices], labels[train_indices], labels[test_indices]


def load_sleep():
    """Returns the sleep data split into train and test parts."""
    features, labels, _ = load_csv(SLEEP_FILE, SLEEP_TARGET, SLEEP_DROPPED_COLUMNS)
    return train_test_split(features, labels)


# CIFAR10: https://www.cs.toronto.edu/~kriz/cifar.html
# The original files are in data/datasets/cifar-10-batches-py.
CIFAR10_DIR = DATASETS_DIR / "cifar-10-batches-py"
CIFAR10_CLASS_NAMES = ("airplane", "automobile", "bird", "cat", "deer", "dog", "frog", "horse", "ship", "truck")
ANIMAL_CLASS_NAMES = ("bird", "cat", "deer", "dog", "frog", "horse")


def _read_cifar10_batch(file_name):
    """Reads one CIFAR10 file and returns its pictures (32x32x3) and labels."""
    with open(CIFAR10_DIR / file_name, "rb") as file:
        batch = pickle.load(file, encoding="bytes")
    images = batch[b"data"].reshape(-1, 3, 32, 32).transpose(0, 2, 3, 1)
    return images, np.array(batch[b"labels"])


def load_cifar10_animals():
    """Returns only the 6 animal classes of CIFAR10, split into train and test parts."""
    train_batches = [_read_cifar10_batch(f"data_batch_{number}") for number in range(1, 6)]
    train_images = np.concatenate([images for images, _ in train_batches])
    train_labels = np.concatenate([labels for _, labels in train_batches])
    test_images, test_labels = _read_cifar10_batch("test_batch")

    animal_ids = [CIFAR10_CLASS_NAMES.index(name) for name in ANIMAL_CLASS_NAMES]
    new_label = {cifar_id: animal_id for animal_id, cifar_id in enumerate(animal_ids)}

    def keep_animals(images, labels):
        """Keeps only the animal pictures and numbers them 0-5."""
        mask = np.isin(labels, animal_ids)
        return images[mask], np.array([new_label[label] for label in labels[mask]])

    train_images, train_labels = keep_animals(train_images, train_labels)
    test_images, test_labels = keep_animals(test_images, test_labels)
    return train_images, test_images, train_labels, test_labels


# Fashion-MNIST: https://github.com/zalandoresearch/fashion-mnist
# The original packed files are in data/datasets/fashion-mnist.
FASHION_DIR = DATASETS_DIR / "fashion-mnist"
FASHION_CLASS_NAMES = ("T-shirt/top", "Trouser", "Pullover", "Dress", "Coat",
                       "Sandal", "Shirt", "Sneaker", "Bag", "Ankle boot")


def _read_idx(file_name, header_size):
    """Unpacks one Fashion-MNIST file and skips its header."""
    with gzip.open(FASHION_DIR / file_name, "rb") as file:
        return np.frombuffer(file.read(), dtype=np.uint8, offset=header_size)


def load_fashion_mnist():
    """Returns Fashion-MNIST split into train and test parts."""
    train_images = _read_idx("train-images-idx3-ubyte.gz", 16).reshape(-1, 28, 28, 1)
    test_images = _read_idx("t10k-images-idx3-ubyte.gz", 16).reshape(-1, 28, 28, 1)
    train_labels = _read_idx("train-labels-idx1-ubyte.gz", 8)
    test_labels = _read_idx("t10k-labels-idx1-ubyte.gz", 8)
    return train_images, test_images, train_labels, test_labels


# colors: made by data/generate_colors.py (random colors, each with one of 11 basic color names)
COLORS_FILE = "colors.csv"
COLOR_CLASS_NAMES = ("black", "white", "gray", "red", "orange", "yellow", "green", "blue", "purple", "pink", "brown")


def load_colors():
    """Returns the colors (red, green, blue) and their names, split into train and test parts."""
    with open(DATASETS_DIR / COLORS_FILE, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    features = np.array([[float(row["red"]), float(row["green"]), float(row["blue"])] for row in rows])
    labels = np.array([COLOR_CLASS_NAMES.index(row["name"]) for row in rows])
    return train_test_split(features, labels)
