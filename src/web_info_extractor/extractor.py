"""Fetch and extract useful information from web pages."""

from typing import TypedDict
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


class ExtractionResult(TypedDict):
    """Information extracted from a web page."""

    title: str
    links: list[str]
    unique_count: int


def parse_html(html: str, base_url: str) -> ExtractionResult:
    """Parse HTML and extract the title and unique HTTP(S) links."""
    soup = BeautifulSoup(html, "html.parser")

    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else ""

    links: list[str] = []
    seen: set[str] = set()

    for anchor in soup.find_all("a"):
        href = anchor.get("href")
        if not isinstance(href, str):
            continue

        href = href.strip()
        if not href:
            continue

        absolute_url = urljoin(base_url, href)
        scheme = urlparse(absolute_url).scheme.lower()
        if scheme not in {"http", "https"}:
            continue

        if absolute_url not in seen:
            seen.add(absolute_url)
            links.append(absolute_url)

    return {
        "title": title,
        "links": links,
        "unique_count": len(links),
    }


class WebExtractor:
    """Fetch web pages and extract their title and HTTP(S) hyperlinks."""

    def __init__(self, timeout: float = 10.0) -> None:
        """Initialize the extractor with a request timeout in seconds."""
        self.timeout = timeout

    def extract(self, url: str) -> ExtractionResult:
        """Fetch a URL and return extracted page information.

        Request and HTTP errors are handled by returning an empty result.
        """
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException:
            return {"title": "", "links": [], "unique_count": 0}

        base_url = getattr(response, "url", url)
        return parse_html(response.text, base_url)
