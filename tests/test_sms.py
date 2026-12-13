from detection.sms_detector import detect_sms


def test_detect_sms(monkeypatch):
    monkeypatch.setattr(
        "detection.sms_detector.predict_sms",
        lambda text: {"label": "spam", "confidence": 0.97},
    )

    result = detect_sms("Win a free prize now")

    assert result["label"] == "spam"
    assert result["is_spam"] is True
    assert result["confidence"] == 0.97


def test_detect_sms_requires_text():
    try:
        detect_sms(" ")
    except ValueError:
        return
    raise AssertionError("Empty SMS text should raise ValueError")


def test_suspicious_sms_language_overrides_weak_ham_prediction(monkeypatch):
    monkeypatch.setattr(
        "detection.sms_detector.predict_sms",
        lambda text: {"label": "ham", "confidence": 0.5039},
    )
    text = (
        "Your account will be blocked today. Click this link immediately "
        "to verify your details and claim your reward."
    )

    result = detect_sms(text)

    assert result["label"] == "spam"
    assert result["is_spam"] is True
    assert result["classification_source"] == "suspicious_language_rules"
    assert {"urgency", "account_threat", "verification_request",
            "reward_or_prize"}.issubset(result["suspicious_signals"])