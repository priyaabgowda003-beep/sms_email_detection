
from functools import lru_cache
from pathlib import Path

import joblib

from config import Config
from utils.text_preprocessing import clean_text


@lru_cache(maxsize=1)
def load_sms_model():
    model_path = Path(Config.SMS_MODEL_PATH)

    if not model_path.exists() or model_path.stat().st_size == 0:
        raise FileNotFoundError(
            "SMS model is missing. Train it using: "
            "python -m ml_models.sms.train"
        )

    return joblib.load(model_path)


def predict_sms(text: str) -> dict:

    # Validate input
    if not isinstance(text, str) or not text.strip():
        raise ValueError("SMS text is required.")

    # Clean input
    cleaned = clean_text(text)

    if not cleaned:
        raise ValueError("SMS contains no valid text after cleaning.")

    # Load trained model
    model = load_sms_model()

    # Predict probabilities
    probabilities = model.predict_proba([cleaned])[0]

    # Get class probabilities
    classes = list(model.classes_)

    ham_index = classes.index("ham")
    spam_index = classes.index("spam")

    ham_probability = float(probabilities[ham_index])
    spam_probability = float(probabilities[spam_index])

    # Get predicted label
    label = str(model.predict([cleaned])[0])

    # Confidence of predicted class
    confidence = (
        spam_probability if label == "spam"
        else ham_probability
    )

    return {
        "label": label,
        "confidence": round(confidence, 4),
        "ham_probability": round(ham_probability, 4),
        "spam_probability": round(spam_probability, 4),
    }


if __name__ == "__main__":

    test_message = (
        "Your account will be blocked today. "
        "Click this link immediately to verify your details "
        "and claim your reward."
    )

    result = predict_sms(test_message)

    print("\nSMS PREDICTION RESULT")
    print("------------------------")
    print("Prediction:", result["label"].upper())
    print("Confidence:", result["confidence"] * 100, "%")
    print("HAM probability:", result["ham_probability"] * 100, "%")
    print("SPAM probability:", result["spam_probability"] * 100, "%")
