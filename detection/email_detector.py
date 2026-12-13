from detection.url_detector import URLDetector
from ml_models.email.predict import predict_email


class EmailDetector:
    def __init__(self, url_detector: URLDetector) -> None:
        self.url_detector = url_detector

    def detect_email(self, subject: str, body: str) -> dict:
        subject = subject or ""
        body = body or ""
        if not subject.strip() and not body.strip():
            raise ValueError("Email subject or body is required.")

        prediction = predict_email(f"{subject}\n{body}")
        url_results = self.url_detector.detect_urls(f"{subject}\n{body}")
        threat_urls = [result for result in url_results if not result["is_safe"]]

        is_spam = prediction["label"] == "spam" or bool(threat_urls)
        return {
            "type": "email",
            "input": f"{subject}\n{body}".strip(),
            "label": "spam" if is_spam else "ham",
            "confidence": (
                1.0 if threat_urls else prediction["confidence"]
            ),
            "is_spam": is_spam,
            "url_results": url_results,
            "threat_urls": threat_urls,
        }
