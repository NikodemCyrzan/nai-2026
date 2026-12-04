import csv
from pathlib import Path

import numpy as np

DATASETS_DIR = Path(__file__).parent / "datasets"

# name -> (file, target column, columns to drop)
# housing: https://raw.githubusercontent.com/jbrownlee/Datasets/master/housing.data
#          (Boston housing, from https://machinelearningmastery.com/standard-machine-learning-datasets/)
# sleep:   https://www.kaggle.com/datasets/vedauv/sleep-health-and-lifestyle-10000-people
DATASETS = {
    "housing": ("housing_dataset.csv", "MEDV", []),
    "sleep": ("sleep_health_lifestyle_dataset.csv", "sleep_disorder", ["person_id"]),
}


def _to_float(value):
    try:
        return float(value)
    except ValueError:
        return None


def load_dataset(name):
    """Returns the feature matrix, the labels (0/1) and the feature names.

    Numeric columns are kept, text columns are one-hot encoded. A numeric target
    with more than two distinct values (housing MEDV) is binarised at its median.
    """
    if name not in DATASETS:
        raise ValueError(f"Unknown dataset '{name}'. Available: {', '.join(DATASETS)}")

    file_name, target_column, dropped_columns = DATASETS[name]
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

    raw_targets = np.array([float(row[target_column]) for row in rows])
    if len(np.unique(raw_targets)) > 2:
        labels = (raw_targets > np.median(raw_targets)).astype(int)
    else:
        labels = (raw_targets > raw_targets.min()).astype(int)

    return features, labels, feature_names


def train_test_split(features, labels, test_size=0.2, seed=42):
    random_generator = np.random.default_rng(seed)
    shuffled_indices = random_generator.permutation(len(labels))
    test_count = int(len(labels) * test_size)
    test_indices, train_indices = shuffled_indices[:test_count], shuffled_indices[test_count:]
    return features[train_indices], features[test_indices], labels[train_indices], labels[test_indices]
