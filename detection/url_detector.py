from urllib.parse import urlparse

from services.web_risk_service import WebRiskService
from utils.url_extractor import extract_urls


class URLDetector:
    def __init__(self, web_risk_service: WebRiskService) -> None:
        self.web_risk_service = web_risk_service

    def detect_url(self, url: str) -> dict:
        url = url.strip()
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("Enter a valid HTTP or HTTPS URL.")

        result = self.web_risk_service.check_url(url)
        return {
            "type": "url",
            "input": url,
            "label": "threat" if result["status"] == "threat" else "safe",
            "confidence": 1.0,
            "is_safe": result["safe"],
            "threat_types": result["threat_types"],
            "web_risk_status": result["status"],
        }

    def detect_urls(self, text: str) -> list[dict]:
        return [self.detect_url(url) for url in extract_urls(text)]