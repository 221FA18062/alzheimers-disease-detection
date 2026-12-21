"""
Blockchain API routes — status and verification endpoints.
"""

from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.models.prediction import Prediction

blockchain_bp = Blueprint("blockchain", __name__, url_prefix="/api/blockchain")


@blockchain_bp.route("/status", methods=["GET"])
@jwt_required()
def blockchain_status():
    """
    Get blockchain connection status and info.

    Response: { "available": bool, "info": { ... } | null }
    """
    from app.services.blockchain_service import is_available, get_blockchain_info

    if not is_available():
        return jsonify({
            "available": False,
            "info": None,
        }), 200

    return jsonify({
        "available": True,
        "info": get_blockchain_info(),
    }), 200


@blockchain_bp.route("/verify/<int:prediction_id>", methods=["GET"])
@jwt_required()
def verify_prediction(prediction_id):
    """
    Verify a prediction's integrity against the blockchain record.

    Response: { "verified": bool, "details": { ... } | null }
    """
    from app.services.blockchain_service import (
        is_available,
        verify_prediction as bc_verify,
    )

    if not is_available():
        return jsonify({
            "verified": False,
            "error": "Blockchain service is not available.",
        }), 503

    # Get prediction from DB (must belong to current user)
    user_id = int(get_jwt_identity())
    prediction = Prediction.query.filter_by(
        id=prediction_id, user_id=user_id
    ).first()

    if not prediction:
        return jsonify({"error": "Prediction not found."}), 404

    if not prediction.tx_hash:
        return jsonify({
            "verified": False,
            "error": "This prediction has no blockchain record.",
        }), 200

    # Verify against blockchain
    result = bc_verify(
        prediction_id=prediction.id,
        prediction_data={
            "detected": prediction.detected,
            "confidence": prediction.confidence,
            "severity": prediction.severity,
            "image_filename": prediction.image_filename,
        },
    )

    if result is None:
        return jsonify({
            "verified": False,
            "error": "Verification failed — could not read blockchain.",
        }), 500

    return jsonify({
        "verified": result["is_valid"],
        "details": {
            "prediction_id": result["prediction_id"],
            "stored_hash": result["stored_hash"],
            "expected_hash": result["expected_hash"],
            "match": result["is_valid"],
            "submitted_by": result["submitted_by"],
            "timestamp": result["timestamp"],
            "contract_address": result["contract_address"],
        },
    }), 200
