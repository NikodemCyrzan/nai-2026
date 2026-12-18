"""Saves charts as PNG files."""

import matplotlib

# draw straight to files, without opening a window
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def save_training_plot(histories, path, title, loss_name):
    """Draws the loss and accuracy after every epoch."""
    figure, (loss_axis, accuracy_axis) = plt.subplots(1, 2, figsize=(12, 4.5))
    for label, history in histories.items():
        prefix = f"{label} " if label else ""
        epochs = np.arange(1, len(history["loss"]) + 1)
        for axis, metric in ((loss_axis, "loss"), (accuracy_axis, "accuracy")):
            line, = axis.plot(epochs, history[metric], label=f"{prefix}train")
            axis.plot(epochs, history[f"val_{metric}"], "--" if label else "-",
                      color=line.get_color() if label else None, label=f"{prefix}validation")
    loss_axis.set_title(f"{title}: Loss ({loss_name})")
    accuracy_axis.set_title(f"{title}: Accuracy")
    for axis in (loss_axis, accuracy_axis):
        axis.set_xlabel("epoch")
        axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=120)
    plt.close(figure)


def save_confusion_matrix(matrix, class_names, path, title):
    """Draws the confusion matrix."""
    size = max(6, len(class_names) * 0.8)
    figure, axis = plt.subplots(figsize=(size + 1, size))
    image = axis.imshow(matrix, cmap="Blues")
    figure.colorbar(image, ax=axis, fraction=0.046, pad=0.04)
    axis.set_xticks(range(len(class_names)), class_names, rotation=45, ha="right")
    axis.set_yticks(range(len(class_names)), class_names)
    axis.set_xlabel("predicted class")
    axis.set_ylabel("actual class")
    axis.set_title(title)
    for row in range(len(class_names)):
        for column in range(len(class_names)):
            color = "white" if matrix[row, column] > matrix.max() / 2 else "black"
            axis.text(column, row, matrix[row, column], ha="center", va="center", color=color)
    figure.tight_layout()
    figure.savefig(path, dpi=120)
    plt.close(figure)


def save_examples(images, true_labels, probabilities, class_names, path, title, count=24):
    """Shows test pictures with the network's answer. Mistakes are red."""
    columns = count // 4
    figure, axes = plt.subplots(4, columns, figsize=(columns * 2, 9))
    for axis, image, true_label, sample_probabilities in zip(axes.ravel(), images, true_labels, probabilities):
        predicted_label = int(np.argmax(sample_probabilities))
        axis.imshow(image.squeeze(), cmap="gray" if image.shape[-1] == 1 else None)
        axis.axis("off")
        color = "green" if predicted_label == true_label else "red"
        axis.set_title(f"{class_names[predicted_label]} ({sample_probabilities[predicted_label]:.0%})\n"
                       f"actual: {class_names[true_label]}", color=color, fontsize=9)
    figure.suptitle(title)
    figure.tight_layout()
    figure.savefig(path, dpi=120)
    plt.close(figure)
