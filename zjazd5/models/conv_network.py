"""Network for pictures (convolutional network)."""

import keras
import numpy as np


class RandomShift(keras.layers.Layer):
    """Moves training pictures by a few random pixels. Faster on PyTorch than Keras RandomTranslation."""

    def __init__(self, max_shift, seed=None, **kwargs):
        """max_shift is the biggest move in pixels."""
        super().__init__(**kwargs)
        self.max_shift = max_shift
        self.seed_generator = keras.random.SeedGenerator(seed)

    def call(self, images, training=False):
        """Moves the pictures only during training."""
        if not training:
            return images
        shift = self.max_shift
        batch_size, height, width, channels = keras.ops.shape(images)
        # add a black border of `shift` pixels on every side
        padded = keras.ops.pad(images, [[0, 0], [shift, shift], [shift, shift], [0, 0]])
        # pick a random top-left corner for every picture
        offsets = keras.random.randint((batch_size, 2), 0, 2 * shift + 1, seed=self.seed_generator)
        rows = offsets[:, 0, None] + keras.ops.arange(height)[None, :]
        columns = offsets[:, 1, None] + keras.ops.arange(width)[None, :]
        # cut out the rows, then the columns, starting at that corner
        rows = keras.ops.broadcast_to(rows[:, :, None, None], (batch_size, height, width + 2 * shift, channels))
        padded = keras.ops.take_along_axis(padded, rows, axis=1)
        columns = keras.ops.broadcast_to(columns[:, None, :, None], (batch_size, height, width, channels))
        return keras.ops.take_along_axis(padded, columns, axis=2)

    def compute_output_shape(self, input_shape):
        """The pictures keep their size."""
        return input_shape


class ConvNetwork:
    """Network that says what is in a picture. Its size is set by filters, convs_per_block and dense_units."""

    def __init__(self, num_classes, filters=(32, 64, 128), convs_per_block=2, dense_units=128, dropout=0.3,
                 horizontal_flip=True, learning_rate=0.001, epochs=60, batch_size=64, validation_split=0.1,
                 patience=8, seed=42):
        """Saves the settings. The network is built in fit."""
        self.num_classes = num_classes
        self.filters = filters
        self.convs_per_block = convs_per_block
        self.dense_units = dense_units
        self.dropout = dropout
        self.horizontal_flip = horizontal_flip
        self.learning_rate = learning_rate
        self.epochs = epochs
        self.batch_size = batch_size
        self.validation_split = validation_split
        self.patience = patience
        self.seed = seed
        self.model = None
        self.history = None

    def _build(self, image_shape):
        """Puts the layers together."""
        # change pixel values from 0-255 to 0-1
        model = keras.Sequential([keras.Input(shape=image_shape), keras.layers.Rescaling(1 / 255)])
        # random flips and moves; they work only during training
        if self.horizontal_flip:
            model.add(keras.layers.RandomFlip("horizontal"))
        model.add(RandomShift(max(1, round(0.1 * image_shape[0])), seed=self.seed))

        for filters in self.filters:
            for _ in range(self.convs_per_block):
                model.add(keras.layers.Conv2D(filters, 3, padding="same", activation="relu"))
                model.add(keras.layers.BatchNormalization())
            model.add(keras.layers.MaxPooling2D())
            model.add(keras.layers.Dropout(self.dropout))
        model.add(keras.layers.Flatten())
        model.add(keras.layers.Dense(self.dense_units, activation="relu"))
        model.add(keras.layers.Dropout(0.5))
        # one probability for every class; together they add up to 1
        model.add(keras.layers.Dense(self.num_classes, activation="softmax"))

        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=self.learning_rate),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )
        return model

    def fit(self, images, labels, callbacks=()):
        """Trains the network and keeps its best version."""
        keras.utils.set_random_seed(self.seed)
        self.model = self._build(images.shape[1:])
        callbacks = [
            keras.callbacks.EarlyStopping(monitor="val_loss", patience=self.patience, restore_best_weights=True),
            # take smaller steps when the result stops getting better
            keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3),
            *callbacks,
        ]
        # mix the pictures first, because Keras always takes the last part of the data for checking
        order = np.random.default_rng(self.seed).permutation(len(labels))
        self.history = self.model.fit(
            images[order],
            labels[order],
            epochs=self.epochs,
            batch_size=self.batch_size,
            validation_split=self.validation_split,
            callbacks=callbacks,
            verbose=0,
        )

    def predict_proba(self, images):
        """Returns the probability of each class for every picture."""
        return self.model.predict(images, batch_size=256, verbose=0)

    def predict(self, images):
        """Returns the most likely class for every picture."""
        return np.argmax(self.predict_proba(images), axis=1)

    def score(self, images, labels):
        """Returns the accuracy."""
        return np.mean(self.predict(images) == labels)

    def count_params(self):
        """Returns the number of weights."""
        return self.model.count_params()

    def summary(self):
        """Returns the list of layers as text."""
        lines = []
        self.model.summary(print_fn=lambda line, **_: lines.append(line))
        return "\n".join(lines)
