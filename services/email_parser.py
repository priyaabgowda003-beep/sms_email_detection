from email import policy
from email.parser import BytesParser

from bs4 import BeautifulSoup

from utils.url_extractor import extract_urls


def parse_raw_email(raw_email: str) -> dict:
    message = BytesParser(policy=policy.default).parsebytes(
        raw_email.encode("utf-8")
    )
    subject = str(message.get("Subject", ""))
    sender = str(message.get("From", ""))

    text_parts = []
    html_parts = []
    if message.is_multipart():
        for part in message.walk():
            content_type = part.get_content_type()
            if content_type == "text/plain":
                text_parts.append(part.get_content())
            elif content_type == "text/html":
                html_parts.append(part.get_content())
    elif message.get_content_type() == "text/html":
        html_parts.append(message.get_content())
    else:
        text_parts.append(message.get_content())

    body = "\n".join(text_parts).strip()
    if not body and html_parts:
        body = "\n".join(
            BeautifulSoup(part, "html.parser").get_text(" ", strip=True)
            for part in html_parts
        )

    combined = f"{subject}\n{body}"
    return {
        "subject": subject,
        "sender": sender,
        "body": body,
        "urls": extract_urls(combined),
    }