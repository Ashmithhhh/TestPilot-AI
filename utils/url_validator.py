"""Target URL validation to enforce testing only authorized applications."""

from __future__ import annotations

from typing import Iterable, Optional
from urllib.parse import urlparse

from utils.config import get_config


class UnauthorizedTargetError(ValueError):
    """Raised when a target URL is malformed or outside authorized domains."""


def validate_target_url(
    url: str,
    allowed_domains: Optional[Iterable[str]] = None,
) -> str:
    """Validate URL scheme and verify hostname is on the authorized allowlist."""
    if not url or not isinstance(url, str):
        raise UnauthorizedTargetError("Target URL must be a non-empty string.")

    cleaned = url.strip()
    parsed = urlparse(cleaned)

    if parsed.scheme not in {"http", "https"}:
        raise UnauthorizedTargetError(
            f"Unsupported URL scheme '{parsed.scheme}'. Only http and https are allowed."
        )

    if not parsed.hostname:
        raise UnauthorizedTargetError(f"Invalid target URL '{cleaned}': missing hostname.")

    domains = {
        d.strip().lower()
        for d in (allowed_domains or get_config().allowed_domains)
        if d.strip()
    }
    hostname = parsed.hostname.lower()

    if hostname not in domains:
        raise UnauthorizedTargetError(
            f"Target host '{hostname}' is not in authorized domains: {sorted(domains)}"
        )

    return cleaned
