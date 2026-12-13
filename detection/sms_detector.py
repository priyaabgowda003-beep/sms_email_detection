from ml_models.sms.predict import predict_sms


SUSPICIOUS_SMS_PATTERNS = {
    "urgency": (
        r"\b(?:immediately|urgent|now|today|right away|act now)\b",
    ),
    "account_threat": (
        r"\b(?:account|profile|service)\b.{0,40}"
        r"\b(?:blocked|suspended|closed|disabled|restricted)\b",
    ),
    "verification_request": (
        r"\b(?:click|tap|follow|open)\b.{0,30}"
        r"\b(?:link|button)\b",
        r"\b(?:verify|confirm|update)\b.{0,30}"
        r"\b(?:details|account|identity|information)\b",
    ),
    "reward_or_prize": (
        r"\b(?:claim|collect|receive|get)\b.{0,20}"
        r"\b(?:reward|prize|cash|gift|refund)\b",
        r"\b(?:won|winner|selected)\b",
    ),
}


def get_suspicious_sms_signals(text: str) -> list[str]:
    import re

    cleaned = text.lower()
    return [
        category
        for category, patterns in SUSPICIOUS_SMS_PATTERNS.items()
        if any(re.search(pattern, cleaned) for pattern in patterns)
    ]


def detect_sms(text: str) -> dict:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("SMS text is required.")

    suspicious_signals = get_suspicious_sms_signals(text)
    if len(suspicious_signals) >= 3:
        return {
            "type": "sms",
            "input": text,
            "label": "spam",
            "confidence": 0.95,
            "is_spam": True,
            "classification_source": "suspicious_language_rules",
            "suspicious_signals": suspicious_signals,
        }

    prediction = predict_sms(text)
    return {
        "type": "sms",
        "input": text,
        "label": prediction["label"],
        "confidence": prediction["confidence"],
        "is_spam": prediction["label"] == "spam",
        "classification_source": "machine_learning",
        "suspicious_signals": suspicious_signals,
    }