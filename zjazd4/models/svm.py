from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


class SVM:
    """SVM classifier (scikit-learn SVC) with feature standardisation.

    kernel: 'linear', 'poly' or 'rbf'.
    """

    def __init__(self, kernel="linear", C=1.0, gamma="scale", degree=3):
        self.model = make_pipeline(StandardScaler(), SVC(kernel=kernel, C=C, gamma=gamma, degree=degree))

    def fit(self, features, labels):
        self.model.fit(features, labels)

    def predict(self, features):
        return self.model.predict(features)

    def score(self, features, labels):
        return self.model.score(features, labels)
