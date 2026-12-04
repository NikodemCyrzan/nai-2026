from zjazd4.data.dataset_parser import DATASETS, load_dataset, train_test_split
from zjazd4.evaluation.metrics import classification_metrics, print_metrics
from zjazd4.models.decision_tree import DecisionTree
from zjazd4.models.svm import SVM


METHODS = {
    "decision-tree-entropy": lambda: DecisionTree(max_depth=10, criterion="entropy"),
    "decision-tree-gini": lambda: DecisionTree(max_depth=10, criterion="gini"),
    "svm-linear": lambda: SVM(kernel="linear"),
    "svm-poly": lambda: SVM(kernel="poly", gamma=0.1),
    "svm-rbf": lambda: SVM(kernel="rbf", gamma=0.05),
}


def choose(prompt, options):
    print(prompt)
    for number, option in enumerate(options, 1):
        print(f"  {number}. {option}")
    while True:
        answer = input("> ").strip()
        if answer in options:
            return answer
        if answer.isdigit() and 1 <= int(answer) <= len(options):
            return options[int(answer) - 1]
        print("Invalid choice, try again.")


def main():
    dataset_name = choose("Select dataset:", list(DATASETS))
    method_name = choose("Select method:", list(METHODS))

    features, labels, _ = load_dataset(dataset_name)
    train_features, test_features, train_labels, test_labels = train_test_split(features, labels)
    print(f"{dataset_name}: {len(train_labels)} train / {len(test_labels)} test samples, {features.shape[1]} features")

    model = METHODS[method_name]()
    model.fit(train_features, train_labels)
    print(f"Train accuracy: {model.score(train_features, train_labels):.3f}")
    print("Test set metrics:")
    print_metrics(classification_metrics(test_labels, model.predict(test_features)))


if __name__ == "__main__":
    main()
