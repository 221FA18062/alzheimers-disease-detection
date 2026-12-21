import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration."""

    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    DEBUG = False

    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///alzheimer.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt-dev-secret-key")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        seconds=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 3600))
    )
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_HEADER_NAME = "Authorization"
    JWT_HEADER_TYPE = "Bearer"

    # OpenAI
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

    # Prediction behavior (reduce false positives on normal / OOD scans)
    # Only report "Detected" when binary model confidence >= this (0.0–1.0).
    BINARY_DETECTION_THRESHOLD = float(os.getenv("BINARY_DETECTION_THRESHOLD", "0.70"))
    # Only run severity model when binary confidence >= this; else return "Inconclusive".
    SEVERITY_MIN_CONFIDENCE = float(os.getenv("SEVERITY_MIN_CONFIDENCE", "0.85"))
    # If max class probability below this, reject as unclear / OOD (0.0–1.0).
    REJECTION_CONFIDENCE_FLOOR = float(os.getenv("REJECTION_CONFIDENCE_FLOOR", "0.60"))

    # Blockchain (Ganache)
    GANACHE_URL = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")


class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG = True


class ProductionConfig(Config):
    """Production configuration."""

    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}
