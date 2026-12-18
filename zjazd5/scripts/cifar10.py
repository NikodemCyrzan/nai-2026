"""
Task 2

Problem:
    Say which of 6 animals is in a small color picture.

Authors:
    Nikodem Cyrzan (s30161)
    Stanislas Hinsinger (s30291)

Usage (from the repository root):
    python -m zjazd5.scripts.cifar10

References:
    https://www.cs.toronto.edu/~kriz/cifar.html
"""

from pathlib import Path

import numpy as np

from zjazd5.data.dataset_parser import ANIMAL_CLASS_NAMES, load_cifar10_animals
from zjazd5.evaluation.metrics import log_confusion_matrix, multiclass_confusion_matrix, print_multiclass_metrics
from zjazd5.evaluation.plots import save_confusion_matrix, save_examples, save_training_plot
from zjazd5.evaluation.training_log import Log, epoch_logger, log_training_summary
from zjazd5.models.conv_network import ConvNetwork

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
LOG_FILE = RESULTS_DIR / "cifar10_output.txt"
TRAINING_PLOT_FILE = RESULTS_DIR / "cifar10_training.png"
CONFUSION_MATRIX_FILE = RESULTS_DIR / "cifar10_confusion_matrix.png"
EXAMPLES_FILE = RESULTS_DIR / "cifar10_examples.png"


def main():
    """Trains the network and saves the results."""
    RESULTS_DIR.mkdir(exist_ok=True)
    log = Log(LOG_FILE)
    train_images, test_images, train_labels, test_labels = load_cifar10_animals()
    log(f"CIFAR10 animals: {len(train_labels)} train / {len(test_labels)} test images {train_images.shape[1:]}, "
        f"classes: {', '.join(ANIMAL_CLASS_NAMES)}")
    log()

    network = ConvNetwork(num_classes=len(ANIMAL_CLASS_NAMES))
    network.fit(train_images, train_labels, callbacks=[epoch_logger(log)])
    log()
    log_training_summary(log, network)
    save_training_plot({"": network.history.history}, TRAINING_PLOT_FILE, "CIFAR10 animals", "categorical cross-entropy")
    log()

    probabilities = network.predict_proba(test_images)
    matrix = multiclass_confusion_matrix(test_labels, np.argmax(probabilities, axis=1), len(ANIMAL_CLASS_NAMES))
    log(f"Train accuracy: {network.score(train_images, train_labels):.3f}")
    log("Test set metrics:")
    print_multiclass_metrics(matrix, ANIMAL_CLASS_NAMES, log)
    log()
    log_confusion_matrix(matrix, ANIMAL_CLASS_NAMES, log, width=8)

    save_confusion_matrix(matrix, ANIMAL_CLASS_NAMES, CONFUSION_MATRIX_FILE,
                          "CIFAR10 animals: confusion matrix (test set)")
    save_examples(test_images, test_labels, probabilities, ANIMAL_CLASS_NAMES, EXAMPLES_FILE,
                  "CIFAR10 animals: test images, predicted class (confidence) and actual class")
    log()
    log(f"Saved {TRAINING_PLOT_FILE.name}, {CONFUSION_MATRIX_FILE.name}, {EXAMPLES_FILE.name}")


if __name__ == "__main__":
    main()
