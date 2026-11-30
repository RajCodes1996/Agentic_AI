
from dataclasses import dataclass
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from config.settings import settings
from src.extraction.url_validator import URLValidator


class WebpageExtractionError(Exception):
    """Raised when webpage extraction fails."""


@dataclass(frozen=True)
class ExtractedPage:
    title: str
    url: str
    text: str
    status_code: int


class WebpageExtractor:
    """Fetches webpages and extracts readable text."""

    MAX_BYTES = 2 * 1024 * 1024
    MAX_REDIRECTS = 5

    REDIRECT_CODES = {301, 302, 303, 307, 308}

    BLOCKED_TAGS = [
        "script",
        "style",
        "noscript",
        "nav",
        "footer",
        "header",
        "aside",
        "form",
        "iframe",
        "svg",
    ]

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (compatible; WebSearchAgent/1.0)"
            )
        })

    def extract(self, url: str) -> ExtractedPage:
        """Fetch a URL and extract its readable HTML content."""

        current_url = url

        for redirect_count in range(self.MAX_REDIRECTS + 1):
            try:
                current_url = URLValidator.validate(current_url)

                response = self.session.get(
                    current_url,
                    timeout=settings.REQUEST_TIMEOUT,
                    allow_redirects=False,
                    stream=True,
                )

                try:
                    if response.status_code in self.REDIRECT_CODES:
                        location = response.headers.get("Location")

                        if not location:
                            raise WebpageExtractionError(
                                "Redirect response has no destination."
                            )

                        if redirect_count >= self.MAX_REDIRECTS:
                            raise WebpageExtractionError(
                                "Too many redirects."
                            )

                        current_url = urljoin(current_url, location)
                        continue

                    response.raise_for_status()

                    content_type = response.headers.get(
                        "Content-Type", ""
                    ).lower()

                    if (
                        "text/html" not in content_type
                        and "application/xhtml+xml" not in content_type
                    ):
                        raise WebpageExtractionError(
                            "URL does not return an HTML webpage."
                        )

                    content_length = response.headers.get("Content-Length")

                    if content_length:
                        try:
                            if int(content_length) > self.MAX_BYTES:
                                raise WebpageExtractionError(
                                    "Webpage exceeds the 2 MB size limit."
                                )
                        except ValueError:
                            raise WebpageExtractionError(
                                "Invalid Content-Length header."
                            )

                    chunks = []
                    total_bytes = 0

                    for chunk in response.iter_content(
                        chunk_size=8192
                    ):
                        if not chunk:
                            continue

                        total_bytes += len(chunk)

                        if total_bytes > self.MAX_BYTES:
                            raise WebpageExtractionError(
                                "Webpage exceeds the 2 MB size limit."
                            )

                        chunks.append(chunk)

                    encoding = response.encoding or "utf-8"
                    html = b"".join(chunks).decode(
                        encoding,
                        errors="replace",
                    )

                    return self._parse_html(
                        html=html,
                        url=current_url,
                        status_code=response.status_code,
                    )

                finally:
                    response.close()

            except WebpageExtractionError:
                raise

            except requests.RequestException as error:
                raise WebpageExtractionError(
                    "Unable to retrieve webpage."
                ) from error

        raise WebpageExtractionError("Too many redirects.")

    def _parse_html(
        self,
        html: str,
        url: str,
        status_code: int,
    ) -> ExtractedPage:
        """Remove unwanted HTML and extract readable text."""

        soup = BeautifulSoup(html, "html.parser")

        title = ""

        if soup.title:
            title = soup.title.get_text(strip=True)

        for tag in soup(self.BLOCKED_TAGS):
            tag.decompose()

        # Prefer article or main content when available.
        main_content = soup.find("article") or soup.find("main")

        if main_content:
            content = main_content
        else:
            content = soup.body or soup

        text = content.get_text(separator=" ", strip=True)

        # Normalize excessive whitespace.
        text = " ".join(text.split())

        if not text:
            raise WebpageExtractionError(
                "No readable text found on the webpage."
            )

        return ExtractedPage(
            title=title,
            url=url,
            text=text,
            status_code=status_code,
        )