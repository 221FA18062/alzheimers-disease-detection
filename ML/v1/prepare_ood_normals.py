"""
Prepare OOD normal brain MRIs (IXI, OASIS) for NotDetected.

- From NIFTI: extract middle axial slice, resize to 224x224, save as JPG.
- From existing JPG/PNG: copy into NotDetected with prefix.

Requires: nibabel for NIFTI (pip install nibabel).

Usage (code-based config):
  1. Edit the CONFIG section below (paths, prefix, max images).
  2. From repo root, run:
       python -m ML.v1.prepare_ood_normals
"""
import os
import sys

# Repo root for relative out-dir
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TARGET_SIZE = (224, 224)

# === CONFIG: edit these values before running =================================
# Exactly one of NIFTI_DIR or IMAGE_DIR should be set to a directory path.
NIFTI_DIR = None  # e.g. "/path/to/IXI-T1-extracted"
IMAGE_DIR = None  # e.g. "/path/to/oasis_jpgs"

# Where to write 224x224 JPGs (defaults to NotDetected split when None)
OUT_DIR = None  # or an absolute path string

# Filename prefix for new images (e.g. "ixi" or "oasis")
PREFIX = "ood"

# Maximum number of images to generate/copy
MAX_IMAGES = 500

# Which axis to slice along for NIFTI volumes:
#   0 ~ sagittal (side view), 1 ~ coronal, 2 ~ axial/top-down (best match to Kaggle)
SLICE_AXIS = 2

# Where in the volume to take the slice (0.0 = bottom, 1.0 = top).
# 0.5 = middle often lands at eye level for IXI; 0.62 puts us above the eyes.
SLICE_FRACTION = 0.62

# Rectangular crop applied after initial 224x224 resize.
# Eyes appear at the TOP of axial IXI slices, so crop more from the top.
CROP_MARGIN_X = 0.05        # 5% from left and right
CROP_MARGIN_TOP = 0.22      # 22% from top — removes eyes / anterior face
CROP_MARGIN_BOTTOM = 0.05   # 5% from bottom — preserve posterior brain

# Orientation tweaks (rotate/flip). Usually not needed after canonical reorientation.
ROTATE_K = 0
FLIP_LEFT_RIGHT = False
FLIP_TOP_BOTTOM = False

# Circular brain mask to hide outer skull background.
APPLY_BRAIN_MASK = True
CIRCLE_RADIUS_FRAC = 0.46   # radius as fraction of min(width, height)
CIRCLE_CENTER_Y_SHIFT = 0.06  # shift circle DOWN (positive) so top edge avoids eyes


def _ensure_nibabel():
    try:
        import nibabel as nib
        return nib
    except ImportError:
        print("nibabel is required for NIFTI. Install with: pip install nibabel")
        sys.exit(1)


def nifti_to_slice(nifti_path, slice_index=None):
    """Load NIFTI, return middle slice along SLICE_AXIS as 2D array."""
    nib = _ensure_nibabel()
    img = nib.load(nifti_path)

    # Reorient to canonical RAS (axis 0=L-R, 1=P-A, 2=I-S) so SLICE_AXIS
    # consistently controls sagittal / coronal / axial views regardless of acquisition.
    try:
        img = nib.as_closest_canonical(img)
    except Exception:
        # Fallback: keep original orientation if canonical conversion fails
        pass

    data = img.get_fdata()

    # Reduce to 3D if there is an extra time/echo dimension
    while data.ndim > 3:
        data = data[..., 0]
    if data.ndim != 3:
        raise ValueError(f"Expected 3D volume, got shape {data.shape}")

    axis = SLICE_AXIS
    if axis == 0:
        n_slices = data.shape[0]
    elif axis == 1:
        n_slices = data.shape[1]
    else:
        n_slices = data.shape[2]

    if slice_index is None:
        slice_index = int(SLICE_FRACTION * n_slices)
    slice_index = min(max(0, slice_index), n_slices - 1)

    if axis == 0:
        sl = data[slice_index, :, :]
    elif axis == 1:
        sl = data[:, slice_index, :]
    else:
        sl = data[:, :, slice_index]

    return sl


def normalize_slice_for_jpg(arr):
    """Normalize 2D array to 0-255 uint8 for saving as JPG (like training data)."""
    import numpy as np

    # Ensure we end up with a 2D array; handle odd shapes robustly.
    arr = np.asarray(arr)
    arr = np.squeeze(arr)
    # If still 3D (e.g. H×W×C or H×W×D), collapse last axis:
    if arr.ndim == 3:
        # If last axis is small (<=4), treat it as channels and average to grayscale.
        if arr.shape[-1] <= 4:
            arr = arr.mean(axis=-1)
        else:
            # Otherwise treat last axis as depth and take middle slice.
            arr = arr[..., arr.shape[-1] // 2]
    if arr.ndim != 2:
        raise ValueError(f"Expected 2D image array, got shape {arr.shape}")

    arr = np.nan_to_num(arr, nan=0.0)
    vmin, vmax = arr.min(), arr.max()
    if vmax > vmin:
        arr = (arr - vmin) / (vmax - vmin)
    else:
        arr = np.zeros_like(arr)
    return (arr * 255).astype(np.uint8)


def crop_brain_region(pil):
    """
    Heuristic crop to reduce skull/eyes/background.

    - Crops a band from top/bottom and a small margin from left/right.
    - Then resizes back to TARGET_SIZE.
    - Adjust CROP_MARGIN_* in the config block to tune.
    """
    from PIL import Image

    w, h = pil.size
    left = int(CROP_MARGIN_X * w)
    right = int(w * (1.0 - CROP_MARGIN_X))
    top = int(CROP_MARGIN_TOP * h)
    bottom = int(h * (1.0 - CROP_MARGIN_BOTTOM))
    # Ensure valid box
    left = max(0, min(left, w - 2))
    right = max(left + 1, min(right, w))
    top = max(0, min(top, h - 2))
    bottom = max(top + 1, min(bottom, h))

    pil = pil.crop((left, top, right, bottom))
    pil = pil.resize(TARGET_SIZE, Image.LANCZOS)
    return pil


def apply_brain_mask(pil):
    """
    Apply a soft circular mask so only the central brain region is visible.

    This helps remove eyes/skull while keeping a roughly brain-shaped region.
    Controlled by APPLY_BRAIN_MASK / CIRCLE_RADIUS_FRAC / CIRCLE_CENTER_Y_SHIFT.
    """
    if not APPLY_BRAIN_MASK:
        return pil

    from PIL import Image, ImageDraw
    import numpy as np

    w, h = pil.size
    r = CIRCLE_RADIUS_FRAC * min(w, h)
    cx = w / 2.0
    # Positive CIRCLE_CENTER_Y_SHIFT moves the circle DOWN (away from eyes at top)
    cy = h / 2.0 + CIRCLE_CENTER_Y_SHIFT * h

    # Create a soft circular mask (0–255)
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    bbox = (cx - r, cy - r, cx + r, cy + r)
    draw.ellipse(bbox, fill=255)

    # Slight blur to avoid hard edges
    try:
        from PIL import ImageFilter
        mask = mask.filter(ImageFilter.GaussianBlur(radius=3))
    except Exception:
        pass

    pil_np = np.array(pil).astype(np.float32)
    mask_np = np.array(mask).astype(np.float32) / 255.0
    # Only expand mask dims for RGB (3D array); grayscale is 2D — no extra dim needed
    if pil_np.ndim == 3:
        mask_np = mask_np[..., None]
    pil_np = pil_np * mask_np
    pil_np = np.clip(pil_np, 0, 255).astype("uint8")
    return Image.fromarray(pil_np)


def process_nifti_dir(nifti_dir, out_dir, prefix, max_images, ext=".jpg"):
    """Convert NIFTI volumes to 224x224 JPGs and save into out_dir."""
    from PIL import Image
    import numpy as np

    nib = _ensure_nibabel()
    os.makedirs(out_dir, exist_ok=True)
    out_dir = os.path.abspath(out_dir)

    candidates = []
    for root, _, files in os.walk(nifti_dir):
        for f in files:
            if f.lower().endswith((".nii", ".nii.gz")):
                candidates.append(os.path.join(root, f))
    candidates.sort()
    if max_images:
        candidates = candidates[: max_images]

    print(f"[prepare_ood_normals] Found {len(candidates)} NIFTI files in {nifti_dir}")

    saved = 0
    for i, path in enumerate(candidates):
        try:
            sl = nifti_to_slice(path)
            sl_u8 = normalize_slice_for_jpg(sl)
            pil = Image.fromarray(sl_u8)
            # Orientation tweaks (rotate/flip) before cropping
            if ROTATE_K % 4:
                pil = pil.rotate(90 * (ROTATE_K % 4), expand=True)
            if FLIP_LEFT_RIGHT:
                pil = pil.transpose(Image.FLIP_LEFT_RIGHT)
            if FLIP_TOP_BOTTOM:
                pil = pil.transpose(Image.FLIP_TOP_BOTTOM)
            pil = pil.resize(TARGET_SIZE, Image.LANCZOS)
            pil = crop_brain_region(pil)
            pil = apply_brain_mask(pil)
            if pil.mode != "RGB":
                pil = pil.convert("RGB")
            name = f"{prefix}_{i+1:04d}{ext}"
            out_path = os.path.join(out_dir, name)
            pil.save(out_path, quality=92)
            saved += 1
        except Exception as e:
            try:
                import numpy as np
                shape = np.asarray(sl).shape if "sl" in locals() else "N/A"
            except Exception:
                shape = "N/A"
            print(f"[prepare_ood_normals] Skip {path} (slice shape={shape}): {e}")
    return saved


def process_image_dir(image_dir, out_dir, prefix, max_images):
    """Copy/resize existing JPG/PNG into out_dir with prefix."""
    from PIL import Image

    os.makedirs(out_dir, exist_ok=True)
    out_dir = os.path.abspath(out_dir)
    candidates = []
    for f in os.listdir(image_dir):
        if f.lower().endswith((".jpg", ".jpeg", ".png")):
            candidates.append(os.path.join(image_dir, f))
    candidates.sort()
    if max_images:
        candidates = candidates[: max_images]

    saved = 0
    for i, path in enumerate(candidates):
        try:
            pil = Image.open(path).convert("RGB")
            # Orientation tweaks for existing images as well
            from PIL import Image as PilImage
            if ROTATE_K % 4:
                pil = pil.rotate(90 * (ROTATE_K % 4), expand=True)
            if FLIP_LEFT_RIGHT:
                pil = pil.transpose(PilImage.FLIP_LEFT_RIGHT)
            if FLIP_TOP_BOTTOM:
                pil = pil.transpose(PilImage.FLIP_TOP_BOTTOM)
            if pil.size != TARGET_SIZE:
                pil = pil.resize(TARGET_SIZE, PilImage.LANCZOS)
            pil = crop_brain_region(pil)
            pil = apply_brain_mask(pil)
            name = f"{prefix}_{i+1:04d}.jpg"
            out_path = os.path.join(out_dir, name)
            pil.save(out_path, quality=92)
            saved += 1
        except Exception as e:
            print(f"Skip {path}: {e}")
    return saved


def main():
    nifti_dir = NIFTI_DIR
    image_dir = IMAGE_DIR
    out_dir = OUT_DIR
    prefix = PREFIX
    max_images = MAX_IMAGES

    if not nifti_dir and not image_dir:
        print("Set either NIFTI_DIR or IMAGE_DIR in the CONFIG section at the top of this file.")
        sys.exit(1)

    if out_dir is None:
        out_dir = os.path.join(REPO_ROOT, "ML", "v1", "datasets", "_binary_split", "NotDetected")
    else:
        out_dir = os.path.abspath(out_dir)

    if nifti_dir:
        nifti_dir = os.path.abspath(nifti_dir)
        if not os.path.isdir(nifti_dir):
            print("Error: not a directory:", nifti_dir)
            sys.exit(1)
        n = process_nifti_dir(nifti_dir, out_dir, prefix, max_images)
        print(f"Saved {n} images from NIFTI to {out_dir} with prefix {prefix}_")
    else:
        image_dir = os.path.abspath(image_dir)
        if not os.path.isdir(image_dir):
            print("Error: not a directory:", image_dir)
            sys.exit(1)
        n = process_image_dir(image_dir, out_dir, prefix, max_images)
        print(f"Saved {n} images to {out_dir} with prefix {prefix}_")


if __name__ == "__main__":
    main()
