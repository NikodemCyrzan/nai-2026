from zjazd4.data.dataset_parser import DATASETS, load_dataset, train_test_split
from zjazd4.evaluation.metrics import classification_metrics
from zjazd4.models.decision_tree import DecisionTree
from zjazd4.models.svm import SVM

SVM_CONFIGS = [
    ("linear", {"kernel": "linear", "C": 1.0}),
    ("linear", {"kernel": "linear", "C": 0.01}),
    ("linear", {"kernel": "linear", "C": 100.0}),
    ("poly", {"kernel": "poly", "degree": 2, "gamma": 0.1}),
    ("poly", {"kernel": "poly", "degree": 3, "gamma": 0.1}),
    ("poly", {"kernel": "poly", "degree": 5, "gamma": 0.1}),
    ("rbf", {"kernel": "rbf", "gamma": 0.001}),
    ("rbf", {"kernel": "rbf", "gamma": 0.05}),
    ("rbf", {"kernel": "rbf", "gamma": 1.0}),
    ("rbf", {"kernel": "rbf", "gamma": 0.05, "C": 0.1}),
    ("rbf", {"kernel": "rbf", "gamma": 0.05, "C": 10.0}),
]


def describe(parameters):
    return ", ".join(f"{name}={value}" for name, value in parameters.items() if name != "kernel")


def evaluate(model, train_features, test_features, train_labels, test_labels):
    model.fit(train_features, train_labels)
    train_accuracy = model.score(train_features, train_labels)
    test_metrics = classification_metrics(test_labels, model.predict(test_features))
    return train_accuracy, test_metrics


def main():
    print("| Dataset | Model | Parameters | Train acc | Test acc | Precision | Recall | F1 |")
    print("|---|---|---|---|---|---|---|---|")
    for dataset_name in DATASETS:
        features, labels, _ = load_dataset(dataset_name)
        split = train_test_split(features, labels)

        experiments = [
            ("decision tree", f"criterion={criterion}, max_depth={depth}", DecisionTree(max_depth=depth, criterion=criterion))
            for criterion in ("entropy", "gini")
            for depth in (3, 5, 10, 20)
        ]
        experiments += [(f"SVM {kernel}", describe(parameters), SVM(**parameters)) for kernel, parameters in SVM_CONFIGS]

        for model_name, parameters, model in experiments:
            train_accuracy, metrics = evaluate(model, *split)
            print(f"| {dataset_name} | {model_name} | {parameters} | {train_accuracy:.3f} | {metrics['accuracy']:.3f} | "
                  f"{metrics['precision']:.3f} | {metrics['recall']:.3f} | {metrics['f1']:.3f} |")


if __name__ == "__main__":
    main()
