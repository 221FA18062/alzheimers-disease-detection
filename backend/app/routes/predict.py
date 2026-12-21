import os
import uuid

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.extensions import db
from app.models.prediction import Prediction
from app.services.model_service import predict

predict_bp = Blueprint("predict", __name__, url_prefix="/api")

# Allowed image extensions
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _get_upload_dir() -> str:
    """Get or create the uploads directory."""
    upload_dir = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "..", "uploads"
    )
    upload_dir = os.path.abspath(upload_dir)
    os.makedirs(upload_dir, exist_ok=True)
    return upload_dir


@predict_bp.route("/predict", methods=["POST"])
@jwt_required()
def predict_mri():
    """
    Accept an MRI image upload, run both models, return prediction.

    Request: multipart/form-data with 'file' field
    Response: {
        "detected": bool,
        "confidence": float,
        "severity": str | null,
        "severity_confidence": float | null,
        "severity_scores": dict | null,
        "prediction_id": int
    }
    """
    # ── Validate file upload ──────────────────────────────────────────────
    if "file" not in request.files:
        return jsonify({"error": "No file provided. Please upload an MRI image."}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No file selected."}), 400

    if not _allowed_file(file.filename):
        return jsonify({
            "error": f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        }), 400

    # Check file size
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)
    if file_size > MAX_FILE_SIZE:
        return jsonify({"error": "File too large. Maximum size is 10 MB."}), 400

    # ── Save file ─────────────────────────────────────────────────────────
    upload_dir = _get_upload_dir()
    ext = file.filename.rsplit(".", 1)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(upload_dir, unique_filename)
    file.save(filepath)

    # ── Run prediction ────────────────────────────────────────────────────
    try:
        result = predict(filepath)
    except FileNotFoundError as e:
        # Models not found
        os.remove(filepath)
        return jsonify({"error": str(e)}), 503
    except Exception as e:
        os.remove(filepath)
        current_app.logger.error(f"Prediction failed: {e}")
        return jsonify({"error": "Prediction failed. Please try again."}), 500

    # ── Save to database ──────────────────────────────────────────────────
    user_id = int(get_jwt_identity())
    prediction = Prediction(
        user_id=user_id,
        image_filename=unique_filename,
        detected=result["detected"],
        confidence=result["confidence"],
        severity=result["severity"],
        severity_confidence=result["severity_confidence"],
    )
    db.session.add(prediction)
    db.session.commit()

    # ── Store on blockchain ───────────────────────────────────────────────
    blockchain_result = None
    try:
        from app.services.blockchain_service import store_prediction as blockchain_store, is_available

        if is_available():
            blockchain_result = blockchain_store(
                prediction_id=prediction.id,
                prediction_data={
                    "detected": result["detected"],
                    "confidence": result["confidence"],
                    "severity": result["severity"],
                    "image_filename": unique_filename,
                },
            )
            if blockchain_result:
                prediction.tx_hash = blockchain_result["tx_hash"]
                prediction.block_number = blockchain_result["block_number"]
                prediction.contract_address = blockchain_result["contract_address"]
                db.session.commit()
    except Exception as e:
        current_app.logger.warning(f"Blockchain storage failed (non-fatal): {e}")

    # ── Return result ─────────────────────────────────────────────────────
    response = {
        **result,
        "prediction_id": prediction.id,
        "image_filename": unique_filename,
    }

    if blockchain_result:
        response["blockchain"] = {
            "tx_hash": blockchain_result["tx_hash"],
            "block_number": blockchain_result["block_number"],
            "contract_address": blockchain_result["contract_address"],
            "data_hash": blockchain_result["data_hash"],
        }

    return jsonify(response), 200


@predict_bp.route("/predictions", methods=["GET"])
@jwt_required()
def get_predictions():
    """
    Get the current user's prediction history.

    Response: { "predictions": [ { ... }, ... ] }
    """
    user_id = int(get_jwt_identity())
    predictions = (
        Prediction.query
        .filter_by(user_id=user_id)
        .order_by(Prediction.created_at.desc())
        .limit(50)
        .all()
    )
    return jsonify({
        "predictions": [p.to_dict() for p in predictions]
    }), 200


@predict_bp.route("/predictions/<int:prediction_id>", methods=["GET"])
@jwt_required()
def get_prediction(prediction_id):
    """Get a single prediction by ID (must belong to current user)."""
    user_id = int(get_jwt_identity())
    prediction = Prediction.query.filter_by(
        id=prediction_id, user_id=user_id
    ).first()

    if not prediction:
        return jsonify({"error": "Prediction not found."}), 404

    return jsonify(prediction.to_dict()), 200
