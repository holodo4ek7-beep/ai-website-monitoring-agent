import re
from bs4 import BeautifulSoup


def normalize_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_monitoring_text(html: str, selector: str | None = None) -> str:
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    if selector:
        selected = soup.select(selector)
        if selected:
            text = " ".join(item.get_text(" ", strip=True) for item in selected)
            return normalize_text(text)

    body = soup.body or soup
    return normalize_text(body.get_text(" ", strip=True))
