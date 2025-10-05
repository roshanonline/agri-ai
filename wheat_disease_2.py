"""Utilities for wheat disease prediction.

This module used to attempt to load Keras/TensorFlow at import time and
to run a video loop. For API-friendly behavior we keep lightweight imports
and provide `predict_image(path)` which returns a JSON-serializable dict
with either a prediction or an informative error message.
"""

from collections import deque
import os
import pickle
import cv2
import numpy as np


def _find_weights_candidate():
    """Search for common weight filenames in the project root."""
    candidates = ["model.h5", "model_weights.h5", "weights.h5"]
    for c in candidates:
        p = os.path.join(os.getcwd(), c)
        if os.path.exists(p):
            return p
    return None


def predict_image(image_path):
    """Predict disease from a single image path.

    Returns a dict suitable for JSON encoding. On success:
      {"prediction": <label>, "scores": [..]}
    On failure returns {"error": <reason>, "message": <human text>}
    """
    # Check inputs
    if not os.path.exists(image_path):
        return {"error": "image_not_found", "message": f"Image not found: {image_path}"}

    model_json_path = os.path.join(os.getcwd(), "model.json")
    label_path = os.path.join(os.getcwd(), "label")

    if not os.path.exists(model_json_path):
        return {"error": "model_json_missing", "message": "model.json not found in project root"}
    if not os.path.exists(label_path):
        return {"error": "label_missing", "message": "label file not found in project root"}

    weights = _find_weights_candidate()
    if weights is None:
        return {"error": "weights_missing", "message": "No weight file found (model.h5, model_weights.h5, weights.h5)"}

    # Import heavy deps only when needed
    try:
        import tensorflow as tf  # type: ignore
        from keras.models import model_from_json
    except ModuleNotFoundError:
        return {"error": "tensorflow_missing", "message": "TensorFlow/Keras not installed in this environment"}
    except Exception as e:
        return {"error": "import_failed", "message": str(e)}

    # Load model architecture
    try:
        with open(model_json_path, 'r') as f:
            model_json = f.read()
        model = model_from_json(model_json)
    except Exception as e:
        return {"error": "load_model_json_failed", "message": str(e)}

    # Load weights
    try:
        model.load_weights(weights)
    except Exception as e:
        return {"error": "load_weights_failed", "message": str(e)}

    # Load labels
    try:
        with open(label_path, 'rb') as f:
            lb = pickle.load(f)
    except Exception as e:
        return {"error": "load_label_failed", "message": str(e)}

    # Read and preprocess image
    try:
        frame = cv2.imread(image_path)
        if frame is None:
            return {"error": "invalid_image", "message": "cv2.imread failed to read the image"}
        mean = np.array([123.68, 116.779, 103.939], dtype="float32")
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, (224, 224)).astype("float32")
        img -= mean
        preds = model.predict(np.expand_dims(img, axis=0))[0]
        i = int(np.argmax(preds))
        if hasattr(lb, 'classes_'):
            label = lb.classes_[i]
        elif isinstance(lb, (list, tuple)):
            label = lb[i]
        else:
            label = str(i)
        return {"prediction": str(label), "scores": preds.tolist()}
    except Exception as e:
        return {"error": "prediction_failed", "message": str(e)}


def show(img):
    """Compatibility wrapper used by the Flask route.

    Returns a dict which Flask can jsonify.
    """
    return predict_image(img)
