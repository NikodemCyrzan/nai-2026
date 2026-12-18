"""NAI zjazd 5: classification with neural networks."""

import os

# Keras can run on different engines. We use PyTorch, because on Windows only PyTorch can use the graphics card.
os.environ.setdefault("KERAS_BACKEND", "torch")
