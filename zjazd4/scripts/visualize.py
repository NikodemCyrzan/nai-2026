from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from zjazd4.data.dataset_parser import DATASETS, load_dataset

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"


def pca_2d(features):
    feature_means = np.mean(features, axis=0)
    feature_standard_deviations = np.std(features, axis=0)
    safe_standard_deviations = np.where(
        feature_standard_deviations == 0,
        1,
        feature_standard_deviations,
    )
    standardized_features = (features - feature_means) / safe_standard_deviations

    _left_singular_vectors, _singular_values, principal_axes_transposed = np.linalg.svd(
        standardized_features,
        full_matrices=False,
    )
    first_two_axes = principal_axes_transposed[:2, :].T
    projected_features = np.matmul(standardized_features, first_two_axes)
    return projected_features


def main():
    figure, plot_axes = plt.subplots(1, len(DATASETS), figsize=(6 * len(DATASETS), 5))
    for dataset_index, dataset_name in enumerate(DATASETS):
        plot_axis = plot_axes[dataset_index]
        features, labels, _ = load_dataset(dataset_name)
        points = pca_2d(features)
        for label, color in ((0, "tab:blue"), (1, "tab:red")):
            points_for_class = points[labels == label]
            first_component = points_for_class[:, 0]
            second_component = points_for_class[:, 1]
            plot_axis.scatter(
                first_component,
                second_component,
                s=8,
                alpha=0.5,
                c=color,
                label=f"class {label}",
            )
        plot_axis.set_title(f"{dataset_name}: PCA projection")
        plot_axis.set_xlabel("PC 1")
        plot_axis.set_ylabel("PC 2")
        plot_axis.legend()

    figure.tight_layout()
    RESULTS_DIR.mkdir(exist_ok=True)
    figure.savefig(RESULTS_DIR / "datasets_pca.png", dpi=120)
    print(f"Saved {RESULTS_DIR / 'datasets_pca.png'}")


if __name__ == "__main__":
    main()
