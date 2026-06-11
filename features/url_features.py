"""
URL-Based Feature Extraction
=============================
Extracts structural and lexical features directly from the URL string.
No network requests are made in this module.
"""

import re
import math
from urllib.parse import urlparse
from collections import Counter


def url_length(url: str) -> int:
    """Return total character length of the URL."""
    return len(url)


def hostname_length(url: str) -> int:
    """Return character length of the hostname portion."""
    try:
        return len(urlparse(url).netloc)
    except Exception:
        return 0


def path_length(url: str) -> int:
    """Return character length of the URL path."""
    try:
        return len(urlparse(url).path)
    except Exception:
        return 0


def count_dots(url: str) -> int:
    """Count the number of dots in the URL."""
    return url.count(".")


def count_hyphens(url: str) -> int:
    """Count the number of hyphens in the URL."""
    return url.count("-")


def count_underscores(url: str) -> int:
    """Count the number of underscores in the URL."""
    return url.count("_")


def count_slashes(url: str) -> int:
    """Count the number of forward slashes in the URL."""
    return url.count("/")


def count_question_marks(url: str) -> int:
    """Count the number of question marks in the URL."""
    return url.count("?")


def count_equals(url: str) -> int:
    """Count the number of equals signs (query params) in the URL."""
    return url.count("=")


def count_at_symbols(url: str) -> int:
    """Count the number of @ symbols (phishing indicator) in the URL."""
    return url.count("@")


def count_ampersands(url: str) -> int:
    """Count the number of & symbols in the URL."""
    return url.count("&")


def count_exclamation(url: str) -> int:
    """Count the number of exclamation marks in the URL."""
    return url.count("!")


def count_percent(url: str) -> int:
    """Count the number of percent-encoded characters in the URL."""
    return url.count("%")


def count_digits(url: str) -> int:
    """Count the number of numeric digits in the URL."""
    return sum(c.isdigit() for c in url)


def has_ip_address(url: str) -> int:
    """Return 1 if the URL contains an IPv4 address in place of a hostname."""
    ipv4_pattern = re.compile(r"(https?://)?(\d{1,3}\.){3}\d{1,3}")
    return int(bool(ipv4_pattern.search(url)))


def has_https(url: str) -> int:
    """Return 1 if the URL uses the HTTPS scheme."""
    return int(url.lower().startswith("https://"))


def has_http(url: str) -> int:
    """Return 1 if the URL uses plain HTTP."""
    return int(
        url.lower().startswith("http://") and not url.lower().startswith("https://")
    )


def subdomain_count(url: str) -> int:
    """Count the number of subdomains (dots in the hostname minus 1)."""
    try:
        netloc = urlparse(url).netloc
        # Remove port if present
        netloc = netloc.split(":")[0]
        parts = netloc.split(".")
        return max(0, len(parts) - 2)
    except Exception:
        return 0


def has_www(url: str) -> int:
    """Return 1 if the URL hostname starts with 'www.'."""
    try:
        netloc = urlparse(url).netloc.lower()
        return int(netloc.startswith("www."))
    except Exception:
        return 0


def url_entropy(url: str) -> float:
    """
    Compute Shannon entropy of the URL string.
    High entropy can indicate randomly generated phishing domains.
    """
    if not url:
        return 0.0
    freq = Counter(url)
    length = len(url)
    entropy = -sum(
        (count / length) * math.log2(count / length) for count in freq.values()
    )
    return round(entropy, 4)


def digit_to_letter_ratio(url: str) -> float:
    """Return the ratio of digits to letters in the URL."""
    letters = sum(c.isalpha() for c in url)
    digits = sum(c.isdigit() for c in url)
    if letters == 0:
        return float(digits)
    return round(digits / letters, 4)


def has_shortener(url: str) -> int:
    """Return 1 if the URL uses a known URL shortening service."""
    shorteners = {
        "bit.ly",
        "tinyurl.com",
        "t.co",
        "goo.gl",
        "ow.ly",
        "is.gd",
        "buff.ly",
        "adf.ly",
        "short.link",
        "rb.gy",
    }
    try:
        netloc = urlparse(url).netloc.lower().replace("www.", "")
        return int(netloc in shorteners)
    except Exception:
        return 0


def has_port(url: str) -> int:
    """Return 1 if a non-standard port is explicitly specified in the URL."""
    try:
        port = urlparse(url).port
        return int(port is not None and port not in (80, 443))
    except Exception:
        return 0


def extract_url_features(url: str) -> dict:
    """
    Compute all URL-based features for a single URL.

    Parameters
    ----------
    url : str
        The raw URL string.

    Returns
    -------
    dict
        Feature name -> numeric value mapping.
    """
    return {
        "url_length": url_length(url),
        "hostname_length": hostname_length(url),
        "path_length": path_length(url),
        "count_dots": count_dots(url),
        "count_hyphens": count_hyphens(url),
        "count_underscores": count_underscores(url),
        "count_slashes": count_slashes(url),
        "count_question_marks": count_question_marks(url),
        "count_equals": count_equals(url),
        "count_at_symbols": count_at_symbols(url),
        "count_ampersands": count_ampersands(url),
        "count_exclamation": count_exclamation(url),
        "count_percent": count_percent(url),
        "count_digits": count_digits(url),
        "has_ip_address": has_ip_address(url),
        "has_https": has_https(url),
        "has_http": has_http(url),
        "subdomain_count": subdomain_count(url),
        "has_www": has_www(url),
        "url_entropy": url_entropy(url),
        "digit_to_letter_ratio": digit_to_letter_ratio(url),
        "has_shortener": has_shortener(url),
        "has_port": has_port(url),
    }
