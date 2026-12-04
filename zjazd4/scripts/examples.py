from zjazd4.data.dataset_parser import load_dataset, train_test_split
from zjazd4.models.decision_tree import DecisionTree
from zjazd4.models.svm import SVM

CLASS_NAMES = {
    "housing": ("below median price", "above median price"),
    "sleep": ("no sleep disorder", "sleep disorder"),
}


def main():
    for dataset_name, class_names in CLASS_NAMES.items():
        features, labels, _ = load_dataset(dataset_name)
        train_features, test_features, train_labels, test_labels = train_test_split(features, labels)

        models = {
            "Decision tree (gini)": DecisionTree(max_depth=10, criterion="gini"),
            "SVM (rbf)": SVM(kernel="rbf", gamma=0.05),
        }
        for model in models.values():
            model.fit(train_features, train_labels)

        print(f"=== {dataset_name} ===")
        for sample_number in range(3):
            sample = test_features[sample_number].reshape(1, -1)
            print(f"Sample {sample_number + 1}: true class = {class_names[test_labels[sample_number]]}")
            for model_name, model in models.items():
                predicted_label = model.predict(sample)[0]
                print(f"  {model_name}: {class_names[predicted_label]}")

        print()

if __name__ == "__main__":
    main()