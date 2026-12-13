from detection.email_detector import EmailDetector
from services.email_parser import parse_raw_email


class FakeURLDetector:
    def detect_urls(self, text):
        return []


def test_parse_raw_email():
    raw_email = (
        "From: sender@example.com\r\n"
        "Subject: Account alert\r\n"
        "Content-Type: text/plain; charset=utf-8\r\n\r\n"
        "Open https://example.com/account now."
    )

    parsed = parse_raw_email(raw_email)

    assert parsed["subject"] == "Account alert"
    assert parsed["sender"] == "sender@example.com"
    assert parsed["urls"] == ["https://example.com/account"]


def test_email_detector(monkeypatch):
    monkeypatch.setattr(
        "detection.email_detector.predict_email",
        lambda text: {"label": "ham", "confidence": 0.82},
    )
    detector = EmailDetector(FakeURLDetector())

    result = detector.detect_email(
        "Project update",
        "The meeting is confirmed for tomorrow.",
    )

    assert result["label"] == "ham"
    assert result["is_spam"] is False