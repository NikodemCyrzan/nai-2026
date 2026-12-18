"""Scores of the models."""

import numpy as np


def confusion_matrix(true_labels, predicted_labels):
    """Counts right and wrong answers of a yes/no task in a 2x2 table."""
    matrix = np.zeros((2, 2), dtype=int)
    for true_label, predicted_label in zip(true_labels, predicted_labels):
        matrix[true_label, predicted_label] += 1
    return matrix


def classification_metrics(true_labels, predicted_labels):
    """Returns accuracy, precision, recall and F1 of a yes/no task."""
    matrix = confusion_matrix(true_labels, predicted_labels)
    true_negatives, false_positives, false_negatives, true_positives = matrix.ravel()
    accuracy = (true_positives + true_negatives) / matrix.sum()
    predicted_positives = true_positives + false_positives
    actual_positives = true_positives + false_negatives
    precision = true_positives / predicted_positives if predicted_positives else 0.0
    recall = true_positives / actual_positives if actual_positives else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"accuracy": accuracy, "precision": precision, "recall": recall, "f1": f1}


def multiclass_confusion_matrix(true_labels, predicted_labels, num_classes):
    """Counts the answers in a table: rows are real classes, columns are predicted classes."""
    matrix = np.zeros((num_classes, num_classes), dtype=int)
    np.add.at(matrix, (true_labels, predicted_labels), 1)
    return matrix


def print_multiclass_metrics(matrix, class_names, log=print):
    """Writes the accuracy and the precision, recall and F1 of every class."""
    log(f"Accuracy: {np.trace(matrix) / matrix.sum():.3f}")
    log(f"{'class':<12} {'precision':>9} {'recall':>9} {'F1':>9}")
    for index, name in enumerate(class_names):
        true_positives = matrix[index, index]
        predicted = matrix[:, index].sum()
        actual = matrix[index, :].sum()
        precision = true_positives / predicted if predicted else 0.0
        recall = true_positives / actual if actual else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        log(f"{name:<12} {precision:9.3f} {recall:9.3f} {f1:9.3f}")


def log_confusion_matrix(matrix, class_names, log=print, width=12):
    """Writes the confusion matrix as text."""
    log("Confusion matrix (rows = actual class, columns = predicted class):")
    log(" " * width + "".join(f"{name[:width - 1]:>{width}}" for name in class_names))
    for name, row in zip(class_names, matrix):
        log(f"{name[:width - 1]:<{width}}" + "".join(f"{value:{width}d}" for value in row))
