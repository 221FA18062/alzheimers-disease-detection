from datetime import datetime
from app.extensions import db


class Prediction(db.Model):
    """Stores each MRI prediction result for history tracking."""

    __tablename__ = "predictions"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    image_filename = db.Column(db.String(255), nullable=False)
    detected = db.Column(db.Boolean, nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    severity = db.Column(db.String(20), nullable=True)  # Mild / Moderate / Severe / None
    severity_confidence = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Blockchain fields
    tx_hash = db.Column(db.String(66), nullable=True)         # 0x + 64 hex chars
    block_number = db.Column(db.Integer, nullable=True)
    contract_address = db.Column(db.String(42), nullable=True) # 0x + 40 hex chars

    # AI explanation (generated once, stored to avoid re-calling OpenAI)
    explanation = db.Column(db.Text, nullable=True)

    # Relationship
    user = db.relationship("User", backref=db.backref("predictions", lazy="dynamic"))

    def to_dict(self):
        """Return a JSON-serializable representation."""
        return {
            "id": self.id,
            "image_filename": self.image_filename,
            "detected": self.detected,
            "confidence": self.confidence,
            "severity": self.severity,
            "severity_confidence": self.severity_confidence,
            "created_at": self.created_at.isoformat(),
            "tx_hash": self.tx_hash,
            "block_number": self.block_number,
            "contract_address": self.contract_address,
            "explanation": self.explanation,
        }

    def __repr__(self):
        return f"<Prediction {self.id} user={self.user_id} detected={self.detected}>"
