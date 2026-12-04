from collections import Counter
import numpy as np


class Node:
    def __init__(self, feature=None, threshold=None, left=None, right=None, *, value=None):
        self.feature = feature
        self.threshold = threshold
        self.left = left
        self.right = right
        self.value = value

    def is_leaf_node(self):
        return self.value is not None


class DecisionTree:
    def __init__(self, min_samples_split=2, max_depth=100, n_features=None, max_thresholds=50, criterion="entropy"):
        if criterion not in ("entropy", "gini"):
            raise ValueError("criterion must be 'entropy' or 'gini'")
        self.criterion = criterion
        self.min_samples_split = min_samples_split
        self.max_depth = max_depth
        self.n_features = n_features
        self.max_thresholds = max_thresholds
        self.root = None

    def fit(self, features, labels):
        self.n_features = features.shape[1] if not self.n_features else min(features.shape[1], self.n_features)
        self.root = self._grow_tree(features, labels)

    def _grow_tree(self, features, labels, depth=0):
        n_samples, n_available_features = features.shape
        n_classes = len(np.unique(labels))

        # check the stopping criteria
        if depth >= self.max_depth or n_classes == 1 or n_samples < self.min_samples_split:
            leaf_value = self._most_common_label(labels)
            return Node(value=leaf_value)

        candidate_features = np.random.choice(n_available_features, self.n_features, replace=False)

        best_feature, best_threshold = self._best_split(features, labels, candidate_features)

        # create child nodes
        left_indices, right_indices = self._split(features[:, best_feature], best_threshold)
        left = self._grow_tree(features[left_indices, :], labels[left_indices], depth + 1)
        right = self._grow_tree(features[right_indices, :], labels[right_indices], depth + 1)
        return Node(best_feature, best_threshold, left, right)

    def _best_split(self, features, labels, candidate_features):
        best_gain = -1
        best_feature, best_threshold = None, None

        for feature_index in candidate_features:
            feature_column = features[:, feature_index]
            thresholds = np.unique(feature_column)
            if len(thresholds) > self.max_thresholds:
                thresholds = np.unique(np.quantile(feature_column, np.linspace(0, 1, self.max_thresholds)))

            for threshold in thresholds:
                gain = self._information_gain(labels, feature_column, threshold)

                if gain > best_gain:
                    best_gain = gain
                    best_feature = feature_index
                    best_threshold = threshold

        return best_feature, best_threshold

    def _information_gain(self, labels, feature_column, threshold):
        parent_impurity = self._impurity(labels)

        left_indices, right_indices = self._split(feature_column, threshold)

        if len(left_indices) == 0 or len(right_indices) == 0:
            return 0

        n_samples = len(labels)
        n_left, n_right = len(left_indices), len(right_indices)
        left_impurity = self._impurity(labels[left_indices])
        right_impurity = self._impurity(labels[right_indices])
        child_impurity = (n_left / n_samples) * left_impurity + (n_right / n_samples) * right_impurity

        return parent_impurity - child_impurity

    def _split(self, feature_column, threshold):
        left_indices = np.argwhere(feature_column <= threshold).flatten()
        right_indices = np.argwhere(feature_column > threshold).flatten()
        return left_indices, right_indices

    def _impurity(self, labels):
        if self.criterion == "gini":
            probabilities = np.bincount(labels) / len(labels)
            return 1 - np.sum(probabilities ** 2)
        return self._entropy(labels)

    def _entropy(self, labels):
        label_counts = np.bincount(labels)
        probabilities = label_counts / len(labels)
        return -np.sum([p * np.log(p) for p in probabilities if p > 0])

    def _most_common_label(self, labels):
        counter = Counter(labels)
        return counter.most_common(1)[0][0]

    def predict(self, features):
        return np.array([self._traverse_tree(sample, self.root) for sample in features])

    def score(self, features, labels):
        return np.mean(self.predict(features) == labels)

    def _traverse_tree(self, sample, node):
        if node.is_leaf_node():
            return node.value

        if sample[node.feature] <= node.threshold:
            return self._traverse_tree(sample, node.left)
        return self._traverse_tree(sample, node.right)
