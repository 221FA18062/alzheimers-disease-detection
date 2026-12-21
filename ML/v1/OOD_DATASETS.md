# OOD normal brain MRIs: OASIS & IXI

Add **out-of-distribution (OOD) normal** brain scans to `_binary_split/NotDetected/` so the binary classifier sees healthy brains from different sources, not just the Kaggle “Non Demented” class. This is improvement **#1** in `improvements.md` and has the highest impact on reducing false positives on real-world normals.

---

## Where to get the data

### IXI (easiest — no sign-up)

- **Site:** [brain-development.org/ixi-dataset](https://brain-development.org/ixi-dataset/)
- **Content:** ~600 **normal, healthy** subjects. T1, T2, and PD-weighted NIFTI images.
- **License:** CC BY-SA 3.0. No registration; direct download.

**Direct download links (NIFTI `.tar`):**

| Modality | URL |
|----------|-----|
| **T1** (recommended) | http://biomedic.doc.ic.ac.uk/brain-development/downloads/IXI/IXI-T1.tar |
| **T2** | http://biomedic.doc.ic.ac.uk/brain-development/downloads/IXI/IXI-T2.tar |
| PD | http://biomedic.doc.ic.ac.uk/brain-development/downloads/IXI/IXI-PD.tar |

- Download **IXI-T1.tar** (and optionally IXI-T2.tar).
- Extract: `tar -xvf IXI-T1.tar` → you get many `.nii` files (e.g. `IXI002-Guys-0828-T1.nii`).

**Acknowledgment:** If you use IXI, cite: *“IXI data from brain-development.org”*.

---

### OASIS-1 (requires free registration)

- **Site:** [www.oasis-brains.org](https://www.oasis-brains.org/) → **Request Access** → [NITRC registration](https://www.nitrc.org/account/register.php)
- **OASIS-1 page:** [sites.wustl.edu/oasisbrains/oasis-1](https://sites.wustl.edu/oasisbrains/oasis-1/)
- **Content:** 416 subjects, cross-sectional T1-weighted MRI. Includes **nondemented** and demented; use only the **nondemented** subjects for OOD normals.
- **Access:** Sign the data use agreement at oasis-brains.org; access is via **NITRC-IR**. You get credentials and download from NITRC.

**Steps:**

1. Go to [oasis-brains.org/access](https://www.oasis-brains.org/access) and complete the data use agreement.
2. Register at [NITRC](https://www.nitrc.org/account/register.php) (institutional email often required).
3. After approval, download **OASIS-1** (cross-sectional) from NITRC. Data are typically in NIFTI or similar; use only subjects marked **nondemented** in the demographic CSV.

**Acknowledgment:** *“Data were provided [in part] by OASIS (OASIS-1: Marcus et al.).”*

---

## What to add to NotDetected

- **Target folder:** `ML/v1/datasets/_binary_split/NotDetected/`
- **Format:** 224×224 JPG or PNG (same as your Kaggle-based training images).
- **Naming:** Use a prefix so you can tell OOD from Kaggle:
  - IXI: `ixi_001.jpg`, `ixi_002.jpg`, …
  - OASIS: `oasis_001.jpg`, `oasis_002.jpg`, …
- **Amount:** 200–500 OOD normals total (e.g. 200 IXI + 200 OASIS, or 300 from one source) is a good target.

---

## Pipeline: NIFTI → 224×224 slices → NotDetected

1. **Download** IXI (and/or OASIS-1) as above.
2. **Extract slices** from NIFTI and save as 224×224 JPGs (one or a few central slices per volume).
3. **Copy** those JPGs into `_binary_split/NotDetected/` with the `ixi_` or `oasis_` prefix.

Use the script in this folder:

```bash
# From repo root or ML/v1
python -m ML.v1.prepare_ood_normals \
  --nifti-dir /path/to/IXI-T1-extracted \
  --out-dir "ML/v1/datasets/_binary_split/NotDetected" \
  --prefix ixi \
  --max-images 300
```

If you already have 224×224 JPG/PNG normals (e.g. from another pipeline), copy them into `NotDetected/` with the chosen prefix; no script needed.

---

## After adding OOD normals

1. **Do not** re-run `dataset_split.py` from scratch (it would overwrite or recreate the split). The script only creates the split; adding files into `NotDetected/` is manual or via `prepare_ood_normals`.
2. Retrain the binary classifier from scratch (Phase 1 + Phase 2) **with Focal Loss** as in `RETRAIN_INSTRUCTIONS.md`.
3. Save the best model to `ML/v1/models/binary_classifier.h5` and point the backend at it.

---

## Quick reference

| Dataset | URL | Registration | Normals |
|---------|-----|--------------|---------|
| **IXI** | https://brain-development.org/ixi-dataset/ | No | ~600 (all healthy) |
| **OASIS-1** | https://www.oasis-brains.org/ → NITRC | Yes (free) | Nondemented subset of 416 |
