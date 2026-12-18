"""Simple network for data in a table."""

import keras
import numpy as np


class DenseNetwork:
    """Network of dense layers. With 2 classes it gives one probability, otherwise one per class."""

    def __init__(self, num_classes=2, hidden_layers=(32, 16), dropout=0.2, learning_rate=0.001, epochs=100,
                 batch_size=32, validation_split=0.1, patience=10, seed=42):
        """Saves the settings. The network is built in fit."""
        self.num_classes = num_classes
        self.hidden_layers = hidden_layers
        self.dropout = dropout
        self.learning_rate = learning_rate
        self.epochs = epochs
        self.batch_size = batch_size
        self.validation_split = validation_split
        self.patience = patience
        self.seed = seed
        self.model = None
        self.history = None

    @property
    def binary(self):
        """True when there are only 2 classes."""
        return self.num_classes == 2

    def _build(self, train_features):
        """Puts the layers together."""
        # learns the average and spread of every column, to put all inputs on the same scale
        normalization = keras.layers.Normalization()
        normalization.adapt(train_features)

        model = keras.Sequential([keras.Input(shape=(train_features.shape[1],)), normalization])
        for units in self.hidden_layers:
            model.add(keras.layers.Dense(units, activation="relu"))
            model.add(keras.layers.Dropout(self.dropout))
        if self.binary:
            model.add(keras.layers.Dense(1, activation="sigmoid"))
        else:
            model.add(keras.layers.Dense(self.num_classes, activation="softmax"))

        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=self.learning_rate),
            loss="binary_crossentropy" if self.binary else "sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )
        return model

    def fit(self, features, labels, callbacks=()):
        """Trains the network and keeps its best version."""
        keras.utils.set_random_seed(self.seed)
        features = np.asarray(features, dtype="float32")
        self.model = self._build(features)
        # stop when the result stops getting better, and keep the best version of the network
        early_stopping = keras.callbacks.EarlyStopping(
            monitor="val_loss", patience=self.patience, restore_best_weights=True
        )
        self.history = self.model.fit(
            features,
            labels,
            epochs=self.epochs,
            batch_size=self.batch_size,
            validation_split=self.validation_split,
            callbacks=[early_stopping, *callbacks],
            verbose=0,
        )

    def predict_proba(self, features):
        """Returns the probabilities for every row."""
        probabilities = self.model.predict(np.asarray(features, dtype="float32"), verbose=0)
        return probabilities.ravel() if self.binary else probabilities

    def predict(self, features):
        """Returns the most likely class for every row."""
        probabilities = self.predict_proba(features)
        if self.binary:
            return (probabilities >= 0.5).astype(int)
        return np.argmax(probabilities, axis=1)

    def score(self, features, labels):
        """Returns the accuracy."""
        return np.mean(self.predict(features) == labels)

    def summary(self):
        """Returns the list of layers as text."""
        lines = []
        self.model.summary(print_fn=lambda line, **_: lines.append(line))
        return "\n".join(lines)
