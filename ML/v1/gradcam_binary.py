"""
GradCAM for v1 binary classifier (ResNet50).
Run on a few correct and incorrect images to see what the model attends to.
Usage (from repo root or ML/v1):
  python -m ML.v1.gradcam_binary path/to/image.jpg
  python -m ML.v1.gradcam_binary path/to/image.jpg --model path/to/binary_classifier.h5
"""
import argparse
import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

# Add project root for imports
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)


def _get_model_path():
    candidates = [
        os.path.join(REPO_ROOT, "ML", "v1", "models", "binary_classifier.h5"),
        os.path.join(os.path.dirname(__file__), "models", "binary_classifier.h5"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


def load_model_and_preprocess(model_path, img_size=(224, 224)):
    import tensorflow as tf
    from tensorflow.keras.applications.resnet50 import preprocess_input

    model = tf.keras.models.load_model(model_path, compile=False)
    # ResNet50 last conv layer name (Keras application)
    layer_name = "resnet50"
    # ResNet50 has a Functional wrapper; we need the last conv layer of the ResNet block
    for layer in model.layers:
        if "resnet50" in layer.name and hasattr(layer, "layers"):
            for l in layer.layers:
                if "conv5_block3_out" in l.name or "conv5_block3_3_conv" in l.name:
                    layer_name = layer.name
                    break
            break

    def preprocess(image_path):
        img = Image.open(image_path).convert("RGB")
        img = img.resize(img_size, Image.LANCZOS)
        x = np.array(img, dtype=np.float32)
        x = np.expand_dims(x, axis=0)
        x = preprocess_input(x)
        return x, img

    return model, layer_name, preprocess


def make_gradcam_heatmap(model, img_array, layer_name, pred_index=0):
    import tensorflow as tf

    grad_model = tf.keras.Model(
        inputs=model.input,
        outputs=[model.get_layer(layer_name).output, model.output]
    )
    with tf.GradientTape() as tape:
        conv_outputs, predictions = grad_model(img_array)
        loss = predictions[:, pred_index]
    grads = tape.gradient(loss, conv_outputs)
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
    conv_outputs = conv_outputs[0]
    heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap)
    heatmap = tf.maximum(heatmap, 0) / (tf.math.reduce_max(heatmap) + 1e-8)
    return heatmap.numpy()


def main():
    parser = argparse.ArgumentParser(description="GradCAM on v1 binary classifier")
    parser.add_argument("image", help="Path to MRI image (jpg/png)")
    parser.add_argument("--model", default=None, help="Path to binary_classifier.h5")
    parser.add_argument("--out", default=None, help="Output path for GradCAM image")
    args = parser.parse_args()

    model_path = args.model or _get_model_path()
    if not model_path or not os.path.exists(model_path):
        print("Error: binary_classifier.h5 not found. Put it in ML/v1/models/ or pass --model")
        sys.exit(1)
    if not os.path.exists(args.image):
        print("Error: image not found:", args.image)
        sys.exit(1)

    model, layer_name, preprocess = load_model_and_preprocess(model_path)
    img_array, pil_img = preprocess(args.image)
    pred = model.predict(img_array, verbose=0)
    prob_detected = float(1.0 - pred[0][0])
    print(f"Prediction: P(Detected)={prob_detected:.3f}")

    # Use class 0 (Detected) for heatmap so we see what pushes "Detected"
    heatmap = make_gradcam_heatmap(model, img_array, layer_name, pred_index=0)
    heatmap = np.array(heatmap)
    import cv2
    heatmap_resized = np.array(
        Image.fromarray((heatmap * 255).astype(np.uint8)).resize(
            (pil_img.width, pil_img.height), Image.BILINEAR
        )
    ) / 255.0
    heatmap_resized = np.clip(heatmap_resized, 0, 1)

    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    axes[0].imshow(pil_img)
    axes[0].set_title("Input")
    axes[0].axis("off")
    axes[1].imshow(pil_img)
    axes[1].imshow(heatmap_resized, cmap="jet", alpha=0.5)
    axes[1].set_title(f"GradCAM (P(Detected)={prob_detected:.2f})")
    axes[1].axis("off")
    plt.tight_layout()
    out_path = args.out or args.image.rsplit(".", 1)[0] + "_gradcam.png"
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    print("Saved:", out_path)
    plt.close()


if __name__ == "__main__":
    main()
