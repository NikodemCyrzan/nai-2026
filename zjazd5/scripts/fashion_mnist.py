"""
Task 3

Problem:
    Say which of 10 kinds of clothes is in a picture. Compare a small and a large network.

Authors:
    Nikodem Cyrzan (s30161)
    Stanislas Hinsinger (s30291)

Usage (from the repository root):
    python -m zjazd5.scripts.fashion_mnist

References:
    https://github.com/zalandoresearch/fashion-mnist
"""

import time
from pathlib import Path

import numpy as np

from zjazd5.data.dataset_parser import FASHION_CLASS_NAMES, load_fashion_mnist
from zjazd5.evaluation.metrics import multiclass_confusion_matrix, print_multiclass_metrics
from zjazd5.evaluation.plots import save_examples, save_training_plot
from zjazd5.evaluation.training_log import Log, epoch_logger, log_training_summary
from zjazd5.models.conv_network import ConvNetwork

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
LOG_FILE = RESULTS_DIR / "fashion_mnist_output.txt"
TRAINING_PLOT_FILE = RESULTS_DIR / "fashion_mnist_training.png"
EXAMPLES_FILE = RESULTS_DIR / "fashion_mnist_examples.png"

# the same kind of network in two sizes
NETWORKS = {
    # 2 blocks with one 3x3 layer each (looking for 16 and 32 shapes), small last layer
    "small": dict(filters=(16, 32), convs_per_block=1, dense_units=64),
    # 3 blocks with two 3x3 layers each (looking for 32, 64 and 128 shapes), bigger last layer
    "large": dict(filters=(32, 64, 128), convs_per_block=2, dense_units=256),
}
COMMON_PARAMETERS = dict(horizontal_flip=True, epochs=40, patience=6)


def main(networks=NETWORKS, common_parameters=COMMON_PARAMETERS, train_limit=None):
    """Trains both networks and saves the results."""
    RESULTS_DIR.mkdir(exist_ok=True)
    log = Log(LOG_FILE)
    train_images, test_images, train_labels, test_labels = load_fashion_mnist()
    if train_limit:
        train_images, train_labels = train_images[:train_limit], train_labels[:train_limit]
    log(f"Fashion-MNIST: {len(train_labels)} train / {len(test_labels)} test images {train_images.shape[1:]}, "
        f"{len(FASHION_CLASS_NAMES)} classes")

    results, histories, trained = {}, {}, {}
    for name, parameters in networks.items():
        log()
        log(f"=== {name} network: {parameters} ===")
        network = ConvNetwork(num_classes=len(FASHION_CLASS_NAMES), **parameters, **common_parameters)
        start = time.perf_counter()
        network.fit(train_images, train_labels, callbacks=[epoch_logger(log)])
        training_time = time.perf_counter() - start
        log()
        log_training_summary(log, network)

        probabilities = network.predict_proba(test_images)
        matrix = multiclass_confusion_matrix(test_labels, np.argmax(probabilities, axis=1), len(FASHION_CLASS_NAMES))
        log("Test set metrics:")
        print_multiclass_metrics(matrix, FASHION_CLASS_NAMES, log)

        histories[name] = network.history.history
        trained[name] = probabilities
        results[name] = (network.count_params(), len(network.history.history["loss"]), training_time,
                         network.score(train_images, train_labels), np.trace(matrix) / matrix.sum())

    log()
    log("| Network | Parameters | Epochs | Training time | Train acc | Test acc |")
    log("|---|---|---|---|---|---|")
    for name, (parameters, epochs, training_time, train_accuracy, test_accuracy) in results.items():
        log(f"| {name} | {parameters:,} | {epochs} | {training_time / 60:.1f} min | {train_accuracy:.3f} | {test_accuracy:.3f} |")

    # charts: training of both networks and example pictures of the better one
    best_name = max(results, key=lambda name: results[name][-1])
    probabilities = trained[best_name]
    save_training_plot(histories, TRAINING_PLOT_FILE, "Fashion-MNIST", "categorical cross-entropy")
    save_examples(test_images, test_labels, probabilities, FASHION_CLASS_NAMES, EXAMPLES_FILE,
                  f"Fashion-MNIST, {best_name} network: predicted class (confidence) and actual class")
    log()
    log(f"Saved {TRAINING_PLOT_FILE.name}, {EXAMPLES_FILE.name}")


if __name__ == "__main__":
    main()
