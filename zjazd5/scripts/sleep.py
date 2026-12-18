"""
Task 1

Problem:
    Guess if a person has a sleep disorder. Compare the network with the tree and SVM from zjazd 4.

Authors:
    Nikodem Cyrzan (s30161)
    Stanislas Hinsinger (s30291)

Usage (from the repository root):
    python -m zjazd5.scripts.sleep

References:
    https://www.kaggle.com/datasets/vedauv/sleep-health-and-lifestyle-10000-people
"""

from pathlib import Path

import numpy as np

from zjazd5.data.dataset_parser import load_sleep
from zjazd5.evaluation.metrics import classification_metrics
from zjazd5.evaluation.plots import save_training_plot
from zjazd5.evaluation.training_log import Log, epoch_logger, log_training_summary
from zjazd5.models.decision_tree import DecisionTree
from zjazd5.models.dense_network import DenseNetwork
from zjazd5.models.svm import SVM

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
LOG_FILE = RESULTS_DIR / "sleep_output.txt"
PLOT_FILE = RESULTS_DIR / "sleep_training.png"


def main():
    """Trains all models and saves the results."""
    RESULTS_DIR.mkdir(exist_ok=True)
    log = Log(LOG_FILE)
    train_features, test_features, train_labels, test_labels = load_sleep()
    log(f"sleep: {len(train_labels)} train / {len(test_labels)} test samples, {train_features.shape[1]} features")
    log(f"class 1 (sleep disorder) share: train {train_labels.mean():.3f}, test {test_labels.mean():.3f}")
    log()

    network = DenseNetwork(num_classes=2)
    network.fit(train_features, train_labels, callbacks=[epoch_logger(log)])
    log()
    log_training_summary(log, network)
    save_training_plot({"": network.history.history}, PLOT_FILE, "sleep", "binary cross-entropy")
    log(f"Saved {PLOT_FILE.name}")
    log()

    # the best tree and SVMs from zjazd 4, trained on the same split of the data
    np.random.seed(42)
    models = {
        "Decision tree (gini, max_depth=5)": DecisionTree(max_depth=5, criterion="gini"),
        "SVM (linear, C=1)": SVM(kernel="linear", C=1.0),
        "SVM (rbf, gamma=0.05)": SVM(kernel="rbf", gamma=0.05),
    }
    for model in models.values():
        model.fit(train_features, train_labels)
    models["Neural network (32-16)"] = network

    log("| Model | Train acc | Test acc | Precision | Recall | F1 |")
    log("|---|---|---|---|---|---|")
    for model_name, model in models.items():
        metrics = classification_metrics(test_labels, model.predict(test_features))
        log(f"| {model_name} | {model.score(train_features, train_labels):.3f} | {metrics['accuracy']:.3f} | "
            f"{metrics['precision']:.3f} | {metrics['recall']:.3f} | {metrics['f1']:.3f} |")


if __name__ == "__main__":
    main()
