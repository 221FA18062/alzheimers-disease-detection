"""
Model Service — Loads trained Keras models and runs MRI predictions.

Single pipeline (v1): Kaggle dataset, ResNet50.
  1. Binary Classifier  → Detected / Not Detected (configurable threshold)
  2. Severity Classifier → Mild / Moderate / Severe (only if Detected and confident)
  Applies confidence gate and rejection floor per ML/v1/improvements.md (#2, #3, #7).
"""

import os
import json
import numpy as np
from PIL import Image

# Lazy-load TensorFlow to avoid slow startup on import
_binary_model = None
_severity_model = None
_binary_classes = None
_severity_classes = None

IMG_SIZE = (224, 224)


def _get_prediction_config():
    """Read threshold/gate config from Flask config if available, else defaults."""
    try:
        from flask import current_app
        return {
            "binary_threshold": getattr(
                current_app.config, "BINARY_DETECTION_THRESHOLD", 0.70
            ),
            "severity_min_confidence": getattr(
                current_app.config, "SEVERITY_MIN_CONFIDENCE", 0.85
            ),
            "rejection_floor": getattr(
                current_app.config, "REJECTION_CONFIDENCE_FLOOR", 0.60
            ),
        }
    except RuntimeError:
        return {
            "binary_threshold": 0.70,
            "severity_min_confidence": 0.85,
            "rejection_floor": 0.60,
        }


def _get_models_dir():
    """Resolve models directory: ML/v1/models only (v1 pipeline)."""
    project_root = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),  # app/services/
        "..", "..", "..",                              # project root
    )
    return os.path.join(project_root, "ML", "v1", "models")


def _first_existing_path(base_dir: str, candidates: list[str]) -> str | None:
    for name in candidates:
        path = os.path.join(base_dir, name)
        if os.path.exists(path):
            return path
    return None


def _load_models():
    """Load both models and class mappings into memory (called once)."""
    global _binary_model, _severity_model, _binary_classes, _severity_classes

    if _binary_model is not None:
        return  # Already loaded

    import tensorflow as tf

    # Suppress TF info logs
    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

    models_dir = _get_models_dir()

    # ── Load Binary Classifier ────────────────────────────────────────────
    binary_path = _first_existing_path(models_dir, [
        "binary_classifier.h5",
    ])
    if not binary_path:
        raise FileNotFoundError(
            f"Binary classifier model not found in {models_dir}. "
            "Expected: binary_classifier.h5"
        )
    _binary_model = tf.keras.models.load_model(binary_path, compile=False)

    binary_classes_path = _first_existing_path(models_dir, [
        "binary_classifier_classes.json",
    ])
    if not binary_classes_path:
        raise FileNotFoundError(
            f"Binary classes json not found in {models_dir}. "
            "Expected: binary_classifier_classes.json"
        )
    with open(binary_classes_path) as f:
        _binary_classes = json.load(f)

    # ── Load Severity Classifier ──────────────────────────────────────────
    severity_path = _first_existing_path(models_dir, [
        "severity_classifier.h5",
    ])
    if not severity_path:
        raise FileNotFoundError(
            f"Severity classifier model not found in {models_dir}. "
            "Expected: severity_classifier.h5"
        )
    _severity_model = tf.keras.models.load_model(severity_path, compile=False)

    severity_classes_path = _first_existing_path(models_dir, [
        "severity_classifier_classes.json",
    ])
    if not severity_classes_path:
        raise FileNotFoundError(
            f"Severity classes json not found in {models_dir}. "
            "Expected: severity_classifier_classes.json"
        )
    with open(severity_classes_path) as f:
        _severity_classes = json.load(f)

    print(f"✓ Binary model loaded from {binary_path}")
    print(f"  Classes: {_binary_classes['class_indices']}")
    print(f"✓ Severity model loaded from {severity_path}")
    print(f"  Classes: {_severity_classes['class_indices']}")


def _preprocess_image(image_path: str) -> np.ndarray:
    """Load and preprocess an image for ResNet50 inference (v1 pipeline)."""
    from tensorflow.keras.applications.resnet50 import preprocess_input

    img = Image.open(image_path).convert("RGB")
    img = img.resize(IMG_SIZE, Image.LANCZOS)
    img_array = np.array(img, dtype=np.float32)
    img_array = np.expand_dims(img_array, axis=0)  # Add batch dimension
    img_array = preprocess_input(img_array)
    return img_array


def predict(image_path: str) -> dict:
    """
    Run the two-model prediction pipeline on an MRI image.

    Applies:
      - Rejection: if max(binary prob) < rejection_floor → inconclusive.
      - Stricter threshold: only "Detected" when P(Detected) >= binary_threshold.
      - Severity gate: only run severity model when binary confidence >= severity_min_confidence.

    Returns:
        {
            "detected": bool,
            "confidence": float,
            "severity": str | None,
            "severity_confidence": float | None,
            "severity_scores": dict | None,
            "rejected": bool,           # True if scan deemed inconclusive / OOD
            "message": str | None,      # Optional user-facing message (e.g. inconclusive)
        }
    """
    _load_models()
    cfg = _get_prediction_config()

    img = _preprocess_image(image_path)

    # ── Step 1: Binary classification ─────────────────────────────────────
    binary_pred = _binary_model.predict(img, verbose=0)
    binary_prob = float(binary_pred[0][0])
    prob_detected = 1.0 - binary_prob
    prob_not_detected = binary_prob
    max_conf = max(prob_detected, prob_not_detected)

    label_map = _binary_classes["label_map"]

    # Rejection (#7): model too uncertain → do not report a clear class
    if max_conf < cfg["rejection_floor"]:
        return {
            "detected": False,
            "confidence": round(max_conf * 100, 1),
            "severity": None,
            "severity_confidence": None,
            "severity_scores": None,
            "rejected": True,
            "message": "Inconclusive — scan may be unclear or not a supported MRI view. Recommend clinical evaluation.",
        }

    # Stricter threshold (#2): only "Detected" when P(Detected) >= binary_threshold
    if prob_detected >= cfg["binary_threshold"]:
        binary_label = label_map["0"]  # Detected
        binary_confidence = prob_detected
    else:
        binary_label = label_map["1"]  # NotDetected
        binary_confidence = prob_not_detected

    detected = binary_label == "Detected"

    result = {
        "detected": detected,
        "confidence": round(binary_confidence * 100, 1),
        "severity": None,
        "severity_confidence": None,
        "severity_scores": None,
        "rejected": False,
        "message": None,
    }

    # Severity gate (#3): only run Model 2 when binary confidence is high enough
    if detected and binary_confidence >= cfg["severity_min_confidence"]:
        severity_pred = _severity_model.predict(img, verbose=0)
        severity_probs = severity_pred[0]

        severity_label_map = _severity_classes["label_map"]
        predicted_idx = int(np.argmax(severity_probs))
        predicted_label = severity_label_map[str(predicted_idx)]
        predicted_confidence = float(severity_probs[predicted_idx])

        severity_scores = {}
        for idx_str, label in severity_label_map.items():
            severity_scores[label] = round(float(severity_probs[int(idx_str)]) * 100, 1)

        result["severity"] = predicted_label
        result["severity_confidence"] = round(predicted_confidence * 100, 1)
        result["severity_scores"] = severity_scores
    elif detected:
        result["message"] = "Inconclusive — recommend clinical evaluation for severity."

    return result


def is_models_loaded() -> bool:
    """Check if models are currently loaded in memory."""
    return _binary_model is not None and _severity_model is not None
