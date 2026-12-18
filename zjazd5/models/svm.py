"""SVM from scikit-learn."""

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


class SVM:
    """SVM classifier."""

    def __init__(self, kernel="linear", C=1.0, gamma="scale", degree=3):
        """kernel is 'linear', 'poly' or 'rbf'."""
        self.model = make_pipeline(StandardScaler(), SVC(kernel=kernel, C=C, gamma=gamma, degree=degree))

    def fit(self, features, labels):
        """Trains the model."""
        self.model.fit(features, labels)

    def predict(self, features):
        """Returns the class for every row."""
        return self.model.predict(features)

    def score(self, features, labels):
        """Returns the accuracy."""
        return self.model.score(features, labels)
