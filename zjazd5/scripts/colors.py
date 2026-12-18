"""
Task 4

Problem:
    Give one of 11 basic color names to a color made of red, green and blue values.

Authors:
    Nikodem Cyrzan (s30161)
    Stanislas Hinsinger (s30291)

Usage (from the repository root):
    python -m zjazd5.scripts.colors

References:
    B. Berlin, P. Kay, Basic Color Terms, 1969.
"""

import colorsys
import sys
from pathlib import Path

import matplotlib

# draw straight to files, without opening a window
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from zjazd5.data.dataset_parser import COLOR_CLASS_NAMES, load_colors
from zjazd5.evaluation.metrics import multiclass_confusion_matrix, print_multiclass_metrics
from zjazd5.evaluation.plots import save_training_plot
from zjazd5.evaluation.training_log import Log, epoch_logger, log_training_summary
from zjazd5.models.dense_network import DenseNetwork

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
LOG_FILE = RESULTS_DIR / "colors_output.txt"
TRAINING_PLOT_FILE = RESULTS_DIR / "colors_training.png"
MAP_FILE = RESULTS_DIR / "colors_map.png"

# colors that do not have one of the 11 basic names: let's see what the network calls them
NAMED_COLORS = {
    "teal": (0, 128, 128), "olive": (128, 128, 0), "navy": (0, 0, 128), "maroon": (128, 0, 0),
    "beige": (245, 245, 220), "salmon": (250, 128, 114), "gold": (255, 215, 0), "turquoise": (64, 224, 208),
    "lavender": (230, 230, 250), "khaki": (240, 230, 140), "coral": (255, 127, 80), "indigo": (75, 0, 130),
}

# one typical shade for every name, used to paint the map of the network's answers
NAME_SHADES = {
    "black": (0, 0, 0), "white": (255, 255, 255), "gray": (128, 128, 128), "red": (220, 20, 20),
    "orange": (255, 140, 0), "yellow": (255, 230, 0), "green": (30, 170, 30), "blue": (30, 60, 220),
    "purple": (140, 40, 180), "pink": (255, 130, 190), "brown": (130, 70, 20),
}


def parse_color(text):
    """Reads a color typed as "255 128 0" or "#ff8000"."""
    text = text.strip()
    if text.startswith("#") and len(text) == 7:
        return tuple(int(text[index:index + 2], 16) for index in (1, 3, 5))
    values = [int(value) for value in text.replace(",", " ").split()]
    if len(values) != 3 or not all(0 <= value <= 255 for value in values):
        raise ValueError
    return tuple(values)


def describe(network, color):
    """Returns the 3 most likely names of a color."""
    probabilities = network.predict_proba(np.array([color]))[0]
    best = np.argsort(probabilities)[::-1][:3]
    return ", ".join(f"{COLOR_CLASS_NAMES[index]} {probabilities[index]:.0%}" for index in best)


def save_color_map(network, path):
    """Draws the real colors next to the names the network gives them."""
    hues = np.linspace(0, 1, 180)
    levels = np.linspace(0, 1, 60)
    planes = {
        "brightness (saturation = 1)": [[colorsys.hsv_to_rgb(hue, 1.0, level) for hue in hues] for level in levels],
        "saturation (brightness = 1)": [[colorsys.hsv_to_rgb(hue, level, 1.0) for hue in hues] for level in levels],
    }
    shades = np.array([NAME_SHADES[name] for name in COLOR_CLASS_NAMES]) / 255
    figure, axes = plt.subplots(2, 2, figsize=(14, 7))
    for row, (y_label, plane) in enumerate(planes.items()):
        colors = np.array(plane)
        predicted = network.predict(colors.reshape(-1, 3) * 255).reshape(colors.shape[:2])
        for column, (image, title) in enumerate(((colors, "real colors"), (shades[predicted], "network's names"))):
            axis = axes[row, column]
            axis.imshow(image, origin="lower", aspect="auto", extent=(0, 360, 0, 1))
            axis.set_title(title)
            axis.set_xlabel("hue (degrees)")
            axis.set_ylabel(y_label)
        # write the name in the middle of every region on the right-hand map
        for index, name in enumerate(COLOR_CLASS_NAMES):
            ys, xs = np.nonzero(predicted == index)
            # red is at both ends of the map, so label each separate part on its own
            columns = np.unique(xs)
            for part in np.split(columns, np.nonzero(np.diff(columns) > 1)[0] + 1):
                in_part = np.isin(xs, part)
                if in_part.sum() > 40:
                    # keep the label inside the map at the edges
                    hue = np.clip(hues[int(np.median(xs[in_part]))] * 360, 10, 350)
                    axes[row, 1].text(hue, levels[int(np.median(ys[in_part]))],
                                      name, ha="center", va="center", fontsize=8,
                                      color="white" if name in ("black", "blue", "brown", "purple") else "black")
    figure.suptitle("Color names: real color (left) and the name chosen by the network (right)")
    figure.tight_layout()
    figure.savefig(path, dpi=120)
    plt.close(figure)


def interactive(network):
    """Asks for colors and prints the network's answer."""
    print()
    print('Enter a color as "R G B" (0-255) or "#rrggbb", empty line to quit.')
    while True:
        try:
            text = input("color> ")
        except EOFError:
            return
        if not text.strip():
            return
        try:
            color = parse_color(text)
        except ValueError:
            print('Use "255 128 0" or "#ff8000".')
            continue
        print(f"  {color}: {describe(network, color)}")


def main():
    """Trains the network, saves the results and asks for colors."""
    RESULTS_DIR.mkdir(exist_ok=True)
    log = Log(LOG_FILE)
    train_features, test_features, train_labels, test_labels = load_colors()
    log(f"colors: {len(train_labels)} train / {len(test_labels)} test colors, {len(COLOR_CLASS_NAMES)} names")
    log("train samples per name: " + ", ".join(
        f"{name} {count}" for name, count in zip(COLOR_CLASS_NAMES, np.bincount(train_labels, minlength=len(COLOR_CLASS_NAMES)))))
    log()

    network = DenseNetwork(num_classes=len(COLOR_CLASS_NAMES), hidden_layers=(64, 64), dropout=0.1, epochs=200,
                           batch_size=64, patience=15)
    network.fit(train_features, train_labels, callbacks=[epoch_logger(log)])
    log()
    log_training_summary(log, network)
    save_training_plot({"": network.history.history}, TRAINING_PLOT_FILE, "colors", "categorical cross-entropy")
    log()

    matrix = multiclass_confusion_matrix(test_labels, network.predict(test_features), len(COLOR_CLASS_NAMES))
    log(f"Train accuracy: {network.score(train_features, train_labels):.3f}")
    log("Test set metrics:")
    print_multiclass_metrics(matrix, COLOR_CLASS_NAMES, log)
    log()

    log("Colors outside the 11 basic names (top 3 answers of the network):")
    for name, color in NAMED_COLORS.items():
        log(f"  {name:<10} {str(color):<16} -> {describe(network, color)}")

    save_color_map(network, MAP_FILE)
    log()
    log(f"Saved {TRAINING_PLOT_FILE.name}, {MAP_FILE.name}")

    if sys.stdin.isatty():
        interactive(network)


if __name__ == "__main__":
    main()
