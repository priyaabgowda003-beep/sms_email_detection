from functools import lru_cache
from pathlib import Path

import joblib

from config import Config
from utils.text_preprocessing import clean_text


@lru_cache(maxsize=1)
def load_email_model():
    model_path = Path(Config.EMAIL_MODEL_PATH)
    if not model_path.exists() or model_path.stat().st_size == 0:
        raise FileNotFoundError(
            f"Email model is missing. Train it with: python -m ml_models.email.train"
        )
    return joblib.load(model_path)


def predict_email(text: str) -> dict:
    cleaned = clean_text(text)
    if not cleaned:
        raise ValueError("Email text is required.")

    model = load_email_model()
    label = str(model.predict([cleaned])[0])
    probabilities = model.predict_proba([cleaned])[0]
    index = list(model.classes_).index(label)
    return {
        "label": label,
        "confidence": round(float(probabilities[index]), 4),
    }