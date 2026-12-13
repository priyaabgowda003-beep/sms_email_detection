import re
from urllib.parse import urlparse


URL_PATTERN = re.compile(
    r"(?i)\b(?:https?://|www\.)[^\s<>\"']+"
)


def extract_urls(text: object) -> list[str]:
    if not isinstance(text, str):
        return []

    urls = []
    for match in URL_PATTERN.findall(text):
        url = match.rstrip(".,;:!?)]}")
        if url.lower().startswith("www."):
            url = "https://" + url
        parsed = urlparse(url)
        if parsed.scheme in {"http", "https"} and parsed.hostname:
            urls.append(url)
    return list(dict.fromkeys(urls))