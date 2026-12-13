
from typing import Any

import requests


class WebRiskError(Exception):
    pass


class WebRiskConfigurationError(WebRiskError):
    pass


class WebRiskAPIError(WebRiskError):
    pass


class WebRiskService:
    def __init__(
        self,
        api_key: str,
        endpoint: str,
        timeout: float,
        threat_types: tuple[str, ...],
    ) -> None:
        self.api_key = api_key.strip()
        self.endpoint = endpoint.strip()
        self.timeout = timeout
        self.threat_types = threat_types

    def check_url(self, url: str) -> dict[str, Any]:
        if not self.api_key:
            raise WebRiskConfigurationError(
                "WEB_RISK_API_KEY is not configured."
            )

        params = {
            "key": self.api_key,
            "uri": url,
            "threatTypes": list(self.threat_types),
        }

        try:
            response = requests.get(
                self.endpoint,
                params=params,
                timeout=self.timeout,
            )
            response.raise_for_status()

        except requests.HTTPError as exc:
            status_code = (
                exc.response.status_code
                if exc.response is not None
                else "Unknown"
            )
            if status_code == 403:
                raise WebRiskAPIError(
                    "Google Web Risk returned HTTP 403. "
                    "Enable the Web Risk API and check API key restrictions."
                ) from None
            raise WebRiskAPIError(
                f"Google Web Risk returned HTTP {status_code}."
            ) from None
        except requests.RequestException:
            raise WebRiskAPIError(
                "Google Web Risk request failed. Check network access."
            ) from None

        try:
            data = response.json()
        except ValueError:
            raise WebRiskAPIError(
                "Google Web Risk returned invalid JSON."
            ) from None

        threat = data.get("threat", {})
        detected_types = threat.get("threatTypes", [])

        is_safe = not bool(detected_types)

        return {
            "status": "safe" if is_safe else "threat",
            "safe": is_safe,
            "threat_types": detected_types,
        }
