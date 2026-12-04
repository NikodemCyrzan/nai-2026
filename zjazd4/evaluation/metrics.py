import numpy as np


def confusion_matrix(true_labels, predicted_labels):
    """Rows are true classes (0, 1), columns are predicted classes."""
    matrix = np.zeros((2, 2), dtype=int)
    for true_label, predicted_label in zip(true_labels, predicted_labels):
        matrix[true_label, predicted_label] += 1
    return matrix


def classification_metrics(true_labels, predicted_labels):
    matrix = confusion_matrix(true_labels, predicted_labels)
    true_negatives, false_positives, false_negatives, true_positives = matrix.ravel()
    accuracy = (true_positives + true_negatives) / matrix.sum()
    predicted_positives = true_positives + false_positives
    actual_positives = true_positives + false_negatives
    precision = true_positives / predicted_positives if predicted_positives else 0.0
    recall = true_positives / actual_positives if actual_positives else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"accuracy": accuracy, "precision": precision, "recall": recall, "f1": f1, "confusion_matrix": matrix}


def print_metrics(metrics):
    print(f"Accuracy:  {metrics['accuracy']:.3f}")
    print(f"Precision: {metrics['precision']:.3f}")
    print(f"Recall:    {metrics['recall']:.3f}")
    print(f"F1 score:  {metrics['f1']:.3f}")
    matrix = metrics["confusion_matrix"]
    print("Confusion matrix (rows = actual class, columns = predicted class):")
    print("                 Predicted 0   Predicted 1")
    print(f"Actual 0          TN = {matrix[0, 0]:5d}   FP = {matrix[0, 1]:5d}")
    print(f"Actual 1          FN = {matrix[1, 0]:5d}   TP = {matrix[1, 1]:5d}")
    print("TN = true negative, FP = false positive, FN = false negative, TP = true positive.")
