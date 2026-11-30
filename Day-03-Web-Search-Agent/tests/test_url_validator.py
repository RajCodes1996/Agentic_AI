
import socket
import pytest

from src.extraction.url_validator import (
    URLValidator,
    UnsafeURLError,
)


def test_valid_https_url(monkeypatch):
    # Simulate a public DNS address.
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))
        ],
    )

    url = "https://example.com/article"

    assert URLValidator.validate(url) == url


def test_reject_empty_url():
    with pytest.raises(UnsafeURLError):
        URLValidator.validate("")


def test_reject_ftp_url():
    with pytest.raises(UnsafeURLError):
        URLValidator.validate("ftp://example.com")


def test_reject_localhost():
    with pytest.raises(UnsafeURLError):
        URLValidator.validate("http://localhost")


def test_reject_private_ip():
    with pytest.raises(UnsafeURLError):
        URLValidator.validate("http://127.0.0.1")


def test_reject_unsupported_port():
    with pytest.raises(UnsafeURLError):
        URLValidator.validate("https://example.com:8080")


def test_reject_credentials():
    with pytest.raises(UnsafeURLError):
        URLValidator.validate("https://user:password@example.com")


def test_reject_private_dns_result(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.168.1.10", 443))
        ],
    )

    with pytest.raises(UnsafeURLError):
        URLValidator.validate("https://example.com")