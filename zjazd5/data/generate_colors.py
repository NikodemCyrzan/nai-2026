"""Makes data/datasets/colors.csv: random colors with one of 11 basic names.

Usage (from the repository root): python -m zjazd5.data.generate_colors
"""

import colorsys
import csv

import numpy as np

from zjazd5.data.dataset_parser import COLOR_CLASS_NAMES, COLORS_FILE, DATASETS_DIR

SAMPLE_COUNT = 20000

# hue ranges in degrees on the color wheel (up to, but not including, the number), checked in order
HUE_NAMES = ((15, "red"), (40, "orange"), (70, "yellow"), (170, "green"), (260, "blue"),
             (300, "purple"), (345, "pink"), (361, "red"))


def color_name(red, green, blue):
    """Gives the basic name of a color from its red, green and blue values."""
    hue, saturation, value = colorsys.rgb_to_hsv(red / 255, green / 255, blue / 255)
    hue *= 360
    if value < 0.2:
        return "black"
    if saturation < 0.15:
        return "white" if value > 0.85 else "gray"
    name = next(name for upper_bound, name in HUE_NAMES if hue < upper_bound)
    if name in ("red", "orange") and value < 0.6:
        return "brown"
    if name == "red" and saturation < 0.5 and value > 0.7:
        return "pink"
    return name


def main():
    """Makes the random colors, names them and saves them to the CSV file."""
    random_generator = np.random.default_rng(42)
    colors = random_generator.integers(0, 256, size=(SAMPLE_COUNT, 3))
    with open(DATASETS_DIR / COLORS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["red", "green", "blue", "name"])
        for red, green, blue in colors:
            writer.writerow([red, green, blue, color_name(red, green, blue)])

    names = [color_name(*color) for color in colors]
    print(f"Saved {SAMPLE_COUNT} colors to {DATASETS_DIR / COLORS_FILE}")
    for name in COLOR_CLASS_NAMES:
        print(f"  {name:<7} {names.count(name):5d}")


if __name__ == "__main__":
    main()
