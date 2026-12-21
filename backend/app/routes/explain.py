from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.extensions import db
from app.models.prediction import Prediction
from app.services.openai_service import generate_explanation

explain_bp = Blueprint("explain", __name__, url_prefix="/api")


@explain_bp.route("/explain", methods=["POST"])
@jwt_required()
def explain():
    """
    Generate an AI explanation for a prediction result.
    If prediction_id is provided and valid, the explanation is stored on that
    prediction so it is only generated once (saves OpenAI credits).

    Request JSON:
        {
            "detected": bool,
            "confidence": float,
            "severity": str | null,
            "severity_confidence": float | null,
            "prediction_id": int | null   (optional; if set, explanation is saved)
        }

    Response:
        { "explanation": str }
    """
    data = request.get_json(silent=True) or {}

    detected = data.get("detected")
    confidence = data.get("confidence")
    severity = data.get("severity")
    severity_confidence = data.get("severity_confidence")
    prediction_id = data.get("prediction_id")

    if detected is None or confidence is None:
        return jsonify({"error": "Missing required fields: detected, confidence"}), 400

    # If prediction_id given, return stored explanation and skip API call when possible
    if prediction_id is not None:
        user_id = int(get_jwt_identity())
        prediction = Prediction.query.filter_by(
            id=int(prediction_id), user_id=user_id
        ).first()
        if not prediction:
            return jsonify({"error": "Prediction not found."}), 404
        if prediction.explanation:
            return jsonify({"explanation": prediction.explanation}), 200

    try:
        explanation = generate_explanation(
            detected=detected,
            confidence=confidence,
            severity=severity,
            severity_confidence=severity_confidence,
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 503
    except Exception as e:
        return jsonify({"error": f"Failed to generate explanation: {str(e)}"}), 500

    # Store on prediction when prediction_id provided
    if prediction_id is not None:
        prediction.explanation = explanation
        db.session.commit()

    return jsonify({"explanation": explanation}), 200
