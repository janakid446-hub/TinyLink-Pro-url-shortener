import ipaddress
from urllib.parse import urlparse

from flask import current_app


RESERVED_ALIASES = {"api", "assets", "css", "dashboard", "favicon.ico", "frontend", "health", "js", "qr"}


def normalize_url(value):
    if not value:
        raise ValueError("URL is required.")

    candidate = value.strip()
    if not candidate.startswith(("http://", "https://")):
        candidate = f"https://{candidate}"

    parsed = urlparse(candidate)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Please enter a valid URL.")
    if parsed.username or parsed.password:
        raise ValueError("URLs with embedded credentials are not allowed.")

    hostname = parsed.hostname
    if not hostname:
        raise ValueError("Please enter a valid URL.")
    if "." not in hostname and hostname != "localhost":
        raise ValueError("Please enter a valid URL with a domain.")
    if _is_private_host(hostname) and not current_app.config.get("ALLOW_PRIVATE_URLS", False):
        raise ValueError("Private, local, and reserved network URLs are not allowed.")

    return candidate


def validate_alias(alias):
    if alias is None or alias.strip() == "":
        return None

    cleaned = alias.strip()
    if len(cleaned) < 3 or len(cleaned) > 32:
        raise ValueError("Custom alias must be 3 to 32 characters.")
    if not cleaned.replace("-", "").replace("_", "").isalnum():
        raise ValueError("Custom alias may only include letters, numbers, hyphens, and underscores.")
    if cleaned.lower() in RESERVED_ALIASES:
        raise ValueError("That custom alias is reserved.")

    return cleaned


def _is_private_host(hostname):
    lowered = hostname.lower().rstrip(".")
    if lowered == "localhost" or lowered.endswith(".localhost"):
        return True

    try:
        address = ipaddress.ip_address(lowered)
    except ValueError:
        return False

    return (
        address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_multicast
        or address.is_reserved
        or address.is_unspecified
    )
