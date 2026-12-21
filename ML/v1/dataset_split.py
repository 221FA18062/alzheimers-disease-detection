import os
import shutil

DATASET_DIR = os.path.expanduser("/Volumes/Programming Vault/MRI Predictor/ML/v1/datasets/Alzheimer's Disease Multiclass Images Dataset")
BINARY_DIR = os.path.expanduser("/Volumes/Programming Vault/MRI Predictor/ML/v1/datasets/_binary_split")
SEVERITY_DIR = os.path.expanduser("/Volumes/Programming Vault/MRI Predictor/ML/v1/datasets/_severity_split")

def create_binary_split(dataset_dir, output_dir):
    if os.path.exists(output_dir):
        print(f"Binary split already exists at {output_dir}")
        return

    not_detected_dir = os.path.join(output_dir, "NotDetected")
    detected_dir = os.path.join(output_dir, "Detected")
    os.makedirs(not_detected_dir, exist_ok=True)
    os.makedirs(detected_dir, exist_ok=True)

    # NonDemented → NotDetected
    src_dir = os.path.join(dataset_dir, "NonDemented")
    for f in os.listdir(src_dir):
        if f.lower().endswith((".jpg", ".jpeg", ".png")):
            src = os.path.join(src_dir, f)
            dst = os.path.join(not_detected_dir, f"non_{f}")
            if not os.path.exists(dst):
                os.symlink(os.path.abspath(src), dst)

    # VeryMild + Mild + Moderate → Detected
    for cls in ["VeryMildDemented", "MildDemented", "ModerateDemented"]:
        src_dir = os.path.join(dataset_dir, cls)
        prefix = cls[:3].lower()
        for f in os.listdir(src_dir):
            if f.lower().endswith((".jpg", ".jpeg", ".png")):
                src = os.path.join(src_dir, f)
                dst = os.path.join(detected_dir, f"{prefix}_{f}")
                if not os.path.exists(dst):
                    os.symlink(os.path.abspath(src), dst)

def create_severity_split(dataset_dir, output_dir):
    if os.path.exists(output_dir):
        print(f"Severity split already exists at {output_dir}")
        return

    severity_classes = {
        "VeryMildDemented": "Mild",
        "MildDemented": "Moderate",
        "ModerateDemented": "Severe",
    }

    for original_name, app_label in severity_classes.items():
        target_dir = os.path.join(output_dir, app_label)
        os.makedirs(target_dir, exist_ok=True)

        src_dir = os.path.join(dataset_dir, original_name)
        for f in os.listdir(src_dir):
            if f.lower().endswith((".jpg", ".jpeg", ".png")):
                src = os.path.join(src_dir, f)
                dst = os.path.join(target_dir, f)
                if not os.path.exists(dst):
                    os.symlink(os.path.abspath(src), dst)

create_binary_split(DATASET_DIR, BINARY_DIR)
create_severity_split(DATASET_DIR, SEVERITY_DIR)