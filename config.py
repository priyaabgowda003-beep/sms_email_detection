import os
from pathlib import Path

from dotenv import load_dotenv


# Project root directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env
load_dotenv(BASE_DIR / ".env")


class Config:

    # Application settings
    BASE_DIR = BASE_DIR

    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "change-this-in-production"
    )

    # Database configuration
    DATABASE_PATH = Path(
        os.getenv(
            "DATABASE_PATH",
            str(BASE_DIR / "database" / "detections.db")
        )
    )

    # Machine learning model paths
    SMS_MODEL_PATH = Path(
        os.getenv(
            "SMS_MODEL_PATH",
            str(BASE_DIR / "models" / "sms_model.joblib")
        )
    )

    EMAIL_MODEL_PATH = Path(
        os.getenv(
            "EMAIL_MODEL_PATH",
            str(BASE_DIR / "models" / "email_model.joblib")
        )
    )

    # Google Web Risk API configuration
    WEB_RISK_API_KEY = os.getenv(
        "WEB_RISK_API_KEY",
        ""
    )

    WEB_RISK_ENDPOINT = os.getenv(
        "WEB_RISK_ENDPOINT",
        "https://webrisk.googleapis.com/v1/uris:search"
    )

    WEB_RISK_TIMEOUT = float(
        os.getenv("WEB_RISK_TIMEOUT", "10")
    )

    WEB_RISK_THREAT_TYPES = (
        "MALWARE",
        "SOCIAL_ENGINEERING",
        "UNWANTED_SOFTWARE"
    )
