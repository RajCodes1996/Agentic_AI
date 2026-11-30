
import pytest
import requests

from src.extraction.webpage_extractor import (
    WebpageExtractor,
    WebpageExtractionError,
)


class FakeResponse:
    def __init__(
        self,
        content=b"",
        status_code=200,
        headers=None,
        encoding="utf-8",
    ):
        self.status_code = status_code
        self.headers = headers or {
            "Content-Type": "text/html; charset=utf-8"
        }
        self.encoding = encoding
        self.content = content
        self.closed = False

    def iter_content(self, chunk_size=8192):
        yield self.content

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(
                f"HTTP error: {self.status_code}"
            )

    def close(self):
        self.closed = True


def make_safe_validator(monkeypatch):
    monkeypatch.setattr(
        "src.extraction.webpage_extractor.URLValidator.validate",
        lambda url: url,
    )


def test_extracts_readable_html(monkeypatch):
    make_safe_validator(monkeypatch)

    html = b"""
    <html>
        <head><title>AI Research</title></head>
        <body>
            <nav>Navigation menu</nav>
            <main>
                <h1>Artificial Intelligence</h1>
                <p>AI is transforming technology.</p>
                <script>Unwanted script</script>
            </main>
            <footer>Copyright information</footer>
        </body>
    </html>
    """

    fake_response = FakeResponse(content=html)

    extractor = WebpageExtractor()

    monkeypatch.setattr(
        extractor.session,
        "get",
        lambda *args, **kwargs: fake_response,
    )

    result = extractor.extract("https://example.com/article")

    assert result.title == "AI Research"
    assert "Artificial Intelligence" in result.text
    assert "transforming technology" in result.text
    assert "Navigation menu" not in result.text
    assert "Unwanted script" not in result.text
    assert "Copyright information" not in result.text
    assert result.status_code == 200
    assert fake_response.closed is True


def test_rejects_non_html_content(monkeypatch):
    make_safe_validator(monkeypatch)

    fake_response = FakeResponse(
        headers={"Content-Type": "application/pdf"}
    )

    extractor = WebpageExtractor()

    monkeypatch.setattr(
        extractor.session,
        "get",
        lambda *args, **kwargs: fake_response,
    )

    with pytest.raises(WebpageExtractionError):
        extractor.extract("https://example.com/file.pdf")


def test_rejects_empty_page(monkeypatch):
    make_safe_validator(monkeypatch)

    fake_response = FakeResponse(
        content=b"<html><body></body></html>"
    )

    extractor = WebpageExtractor()

    monkeypatch.setattr(
        extractor.session,
        "get",
        lambda *args, **kwargs: fake_response,
    )

    with pytest.raises(WebpageExtractionError):
        extractor.extract("https://example.com/empty")


def test_rejects_oversized_content(monkeypatch):
    make_safe_validator(monkeypatch)

    fake_response = FakeResponse(
        headers={
            "Content-Type": "text/html",
            "Content-Length": str(WebpageExtractor.MAX_BYTES + 1),
        }
    )

    extractor = WebpageExtractor()

    monkeypatch.setattr(
        extractor.session,
        "get",
        lambda *args, **kwargs: fake_response,
    )

    with pytest.raises(WebpageExtractionError):
        extractor.extract("https://example.com/large")


def test_rejects_http_errors(monkeypatch):
    make_safe_validator(monkeypatch)

    fake_response = FakeResponse(status_code=404)

    extractor = WebpageExtractor()

    monkeypatch.setattr(
        extractor.session,
        "get",
        lambda *args, **kwargs: fake_response,
    )

    with pytest.raises(WebpageExtractionError):
        extractor.extract("https://example.com/missing")


def test_rejects_unsafe_redirect(monkeypatch):
    calls = []

    def validate(url):
        calls.append(url)

        if "localhost" in url:
            from src.extraction.url_validator import UnsafeURLError
            raise UnsafeURLError("Unsafe redirect destination.")

        return url

    monkeypatch.setattr(
        "src.extraction.webpage_extractor.URLValidator.validate",
        validate,
    )

    fake_response = FakeResponse(
        status_code=302,
        headers={"Location": "http://localhost/admin"},
    )

    extractor = WebpageExtractor()

    monkeypatch.setattr(
        extractor.session,
        "get",
        lambda *args, **kwargs: fake_response,
    )

    with pytest.raises(Exception):
        extractor.extract("https://example.com/redirect")

    assert len(calls) == 2
    assert fake_response.closed is True