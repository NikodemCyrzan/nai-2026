"""Writes the training progress to the screen and to a file."""

import keras
import numpy as np


class Log:
    """Prints a line and also saves it to the log file."""

    def __init__(self, path):
        """Opens the log file."""
        self.file = open(path, "w", encoding="utf-8")

    def __call__(self, line=""):
        """Prints the line and saves it."""
        print(line)
        self.file.write(line + "\n")
        self.file.flush()


def epoch_logger(log):
    """Returns a helper that writes the scores after every epoch."""

    def on_epoch_end(epoch, logs):
        """Writes the scores of one epoch."""
        log(f"Epoch {epoch + 1:3d}: loss = {logs['loss']:.4f}, accuracy = {logs['accuracy']:.4f}, "
            f"val_loss = {logs['val_loss']:.4f}, val_accuracy = {logs['val_accuracy']:.4f}")

    return keras.callbacks.LambdaCallback(on_epoch_end=on_epoch_end)


def log_training_summary(log, network):
    """Writes the network layers and the best epoch."""
    log(network.summary())
    history = network.history.history
    best_epoch = int(np.argmin(history["val_loss"])) + 1
    log(f"Stopped after {len(history['loss'])} epochs, best weights from epoch {best_epoch} (lowest val_loss).")
