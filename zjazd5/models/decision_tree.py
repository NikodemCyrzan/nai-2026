"""Decision tree from scikit-learn."""

from sklearn.tree import DecisionTreeClassifier


class DecisionTree:
    """Decision tree classifier."""

    def __init__(self, max_depth=None, criterion="gini", min_samples_split=2, seed=42):
        """criterion is 'gini' or 'entropy'."""
        self.model = DecisionTreeClassifier(
            criterion=criterion, max_depth=max_depth, min_samples_split=min_samples_split, random_state=seed
        )

    def fit(self, features, labels):
        """Builds the tree."""
        self.model.fit(features, labels)

    def predict(self, features):
        """Returns the class for every row."""
        return self.model.predict(features)

    def score(self, features, labels):
        """Returns the accuracy."""
        return self.model.score(features, labels)
