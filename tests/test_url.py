import pytest

from detection.url_detector import URLDetector


class FakeWebRisk:
    def __init__(self, response):
        self.response = response

    def check_url(self, url):
        return self.response


def test_safe_url():
    detector = URLDetector(
        FakeWebRisk({"status": "safe", "safe": True, "threat_types": []})
    )

    result = detector.detect_url("https://example.com")

    assert result["label"] == "safe"
    assert result["is_safe"] is True


def test_threat_url():
    detector = URLDetector(
        FakeWebRisk(
            {
                "status": "threat",
                "safe": False,
                "threat_types": ["SOCIAL_ENGINEERING"],
            }
        )
    )

    result = detector.detect_url("https://bad.example")

    assert result["label"] == "threat"
    assert result["threat_types"] == ["SOCIAL_ENGINEERING"]


def test_invalid_url():
    detector = URLDetector(FakeWebRisk({}))

    with pytest.raises(ValueError):
        detector.detect_url("not-a-url")