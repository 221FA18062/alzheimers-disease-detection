"""
Focal Loss for binary classification (Keras).
Use per ML/v1/improvements.md #4 — reduces over-detection on normals vs class weighting.
"""
from tensorflow.keras import backend as K


def focal_binary_loss(gamma=2.0, alpha=0.25, label_smoothing=0.0):
    """
    Focal loss for binary classification.
    FL(p) = -alpha * (1 - p_t)^gamma * log(p_t).
    When using this loss, do not pass class_weight in model.fit().

    Args:
        gamma: focusing parameter (default 2).
        alpha: weight for positive class (default 0.25).
        label_smoothing: soften 0/1 targets (default 0, try 0.05 for #9).
    """
    def _loss(y_true, y_pred):
        y_pred = K.clip(K.squeeze(y_pred, axis=-1), K.epsilon(), 1.0 - K.epsilon())
        y_true = K.cast(K.squeeze(y_true, axis=-1), y_pred.dtype)
        if label_smoothing > 0:
            y_true = y_true * (1 - label_smoothing) + 0.5 * label_smoothing
        pt = y_true * y_pred + (1 - y_true) * (1 - y_pred)
        alpha_t = y_true * alpha + (1 - y_true) * (1 - alpha)
        focal_weight = alpha_t * (1 - pt) ** gamma
        bce = -K.log(pt)
        return K.mean(focal_weight * bce)
    return _loss
