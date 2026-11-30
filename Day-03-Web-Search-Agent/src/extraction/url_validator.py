
import ipaddress
import socket
from urllib.parse import urlsplit


class UnsafeURLError(ValueError):
    """Raised when a URL is invalid or unsafe to fetch."""


class URLValidator:
    """Validates external HTTP/HTTPS URLs before fetching."""

    ALLOWED_PORTS = {80, 443}

    @staticmethod
    def validate(url: str) -> str:
        if not isinstance(url, str) or not url.strip():
            raise UnsafeURLError("URL must be a non-empty string.")

        url = url.strip()

        try:
            parsed = urlsplit(url)

            if parsed.scheme.lower() not in {"http", "https"}:
                raise UnsafeURLError("Only HTTP and HTTPS URLs are allowed.")

            if not parsed.hostname:
                raise UnsafeURLError("URL must contain a hostname.")

            if parsed.username or parsed.password:
                raise UnsafeURLError("URLs containing credentials are not allowed.")

            hostname = parsed.hostname.lower().rstrip(".")

            if hostname in {"localhost", "localhost.localdomain"}:
                raise UnsafeURLError("Localhost URLs are not allowed.")

            port = parsed.port or (443 if parsed.scheme.lower() == "https" else 80)

            if port not in URLValidator.ALLOWED_PORTS:
                raise UnsafeURLError("Only ports 80 and 443 are allowed.")

            # Reject private, loopback, reserved and other non-public IPs.
            try:
                address = ipaddress.ip_address(hostname)
                if not address.is_global:
                    raise UnsafeURLError("Non-public IP addresses are not allowed.")
            except ValueError:
                # Not an IP literal; validate its DNS-resolved addresses.
                try:
                    addresses = socket.getaddrinfo(
                        hostname,
                        port,
                        type=socket.SOCK_STREAM,
                    )
                except socket.gaierror as error:
                    raise UnsafeURLError("Unable to resolve hostname.") from error

                if not addresses:
                    raise UnsafeURLError("Hostname has no valid IP addresses.")

                for address_info in addresses:
                    resolved_ip = ipaddress.ip_address(
                        address_info[4][0]
                    )

                    if not resolved_ip.is_global:
                        raise UnsafeURLError(
                            "Hostname resolves to a non-public IP address."
                        )

            return url

        except UnsafeURLError:
            raise
        except ValueError as error:
            raise UnsafeURLError("Malformed URL.") from error