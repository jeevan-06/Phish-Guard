"""
Domain-Based Feature Extraction
================================
Extracts features from domain registration metadata (WHOIS) and DNS records.
Network calls are wrapped with timeouts and graceful fallbacks so the
pipeline never stalls on an unresponsive server.
"""

import re
import socket
import datetime
from urllib.parse import urlparse

try:
    import tldextract

    _TLDEXTRACT_AVAILABLE = True
except ImportError:
    _TLDEXTRACT_AVAILABLE = False

try:
    import whois as python_whois

    _WHOIS_AVAILABLE = True
except ImportError:
    _WHOIS_AVAILABLE = False

try:
    import dns.resolver

    _DNS_AVAILABLE = True
except ImportError:
    _DNS_AVAILABLE = False


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _extract_domain(url: str) -> str:
    """Return the registered domain (e.g. 'google.com') from a URL."""
    if _TLDEXTRACT_AVAILABLE:
        ext = tldextract.extract(url)
        if ext.suffix:
            return f"{ext.domain}.{ext.suffix}"
        elif ext.subdomain:
            return f"{ext.subdomain}.{ext.domain}"
        else:
            return ext.domain
    # Fallback: naive netloc strip
    try:
        netloc = urlparse(url).netloc.split(":")[0]
        parts = netloc.split(".")
        return ".".join(parts[-2:]) if len(parts) >= 2 else netloc
    except Exception:
        return ""


def _get_whois_data(domain: str) -> dict:
    """
    Attempt to retrieve WHOIS data for a domain.
    Returns an empty dict on any failure so callers can use .get() safely.
    """
    if not _WHOIS_AVAILABLE or not domain:
        return {}
    try:
        data = python_whois.whois(domain)
        return data if isinstance(data, dict) else data.__dict__
    except Exception:
        return {}


# ---------------------------------------------------------------------------
# Individual feature functions
# ---------------------------------------------------------------------------


def domain_length(url: str) -> int:
    """Return the character length of the registered domain."""
    return len(_extract_domain(url))


def has_suspicious_tld(url: str) -> int:
    """Return 1 if the domain uses a TLD commonly associated with phishing."""
    suspicious_tlds = {
        ".xyz",
        ".tk",
        ".ml",
        ".ga",
        ".cf",
        ".gq",
        ".pw",
        ".top",
        ".click",
        ".link",
        ".work",
        ".loan",
        ".download",
        ".stream",
        ".win",
        ".accountant",
        ".science",
        ".date",
    }
    try:
        from urllib.parse import urlparse

        netloc = urlparse(url).netloc.lower().split(":")[0]
        return int(any(netloc.endswith(tld) for tld in suspicious_tlds))
    except Exception:
        return 0


def digit_in_domain(url: str) -> int:
    """Return 1 if the registered domain contains at least one digit."""
    domain = _extract_domain(url)
    return int(any(c.isdigit() for c in domain.split(".")[0]))


def hyphen_in_domain(url: str) -> int:
    """Return 1 if the registered domain contains a hyphen."""
    domain = _extract_domain(url)
    return int("-" in domain.split(".")[0])


def domain_token_count(url: str) -> int:
    """Return the number of tokens when splitting the domain by hyphens and dots."""
    domain = _extract_domain(url)
    tokens = re.split(r"[-.]", domain)
    return len([t for t in tokens if t])


def is_ip_domain(url: str) -> int:
    """Return 1 if the hostname resolves to an IP string directly (not a name)."""
    try:
        netloc = urlparse(url).netloc.split(":")[0]
        socket.inet_aton(netloc)
        return 1
    except Exception:
        return 0


def domain_age_days(url: str) -> int:
    """
    Return the age of the domain in days based on WHOIS creation date.
    Returns -1 when WHOIS lookup fails or creation date is unavailable.
    Phishing domains are typically very recently registered.
    """
    domain = _extract_domain(url)
    data = _get_whois_data(domain)
    creation = data.get("creation_date")
    if creation is None:
        return -1
    if isinstance(creation, list):
        creation = creation[0]
    if not isinstance(creation, datetime.datetime):
        return -1
    creation = creation.replace(tzinfo=None)
    age = (datetime.datetime.utcnow() - creation).days
    return max(0, age)


def domain_expiry_days(url: str) -> int:
    """
    Return the number of days until domain expiry.
    Returns -1 when unavailable. Short expiry is a phishing indicator.
    """
    domain = _extract_domain(url)
    data = _get_whois_data(domain)
    expiry = data.get("expiration_date")
    if expiry is None:
        return -1
    if isinstance(expiry, list):
        expiry = expiry[0]
    if not isinstance(expiry, datetime.datetime):
        return -1
    expiry = expiry.replace(tzinfo=None)
    days_left = (expiry - datetime.datetime.utcnow()).days
    return days_left


def whois_registered(url: str) -> int:
    """Return 1 if WHOIS data is available (i.e., domain is registered)."""
    domain = _extract_domain(url)
    data = _get_whois_data(domain)
    return int(bool(data.get("creation_date")))


def has_mx_record(url: str) -> int:
    """Return 1 if the domain has at least one MX (mail exchange) DNS record."""
    if not _DNS_AVAILABLE:
        return -1
    domain = _extract_domain(url)
    try:
        dns.resolver.resolve(domain, "MX", lifetime=3)
        return 1
    except Exception:
        return 0


def has_a_record(url: str) -> int:
    """Return 1 if the domain resolves to at least one A record."""
    if not _DNS_AVAILABLE:
        return -1
    domain = _extract_domain(url)
    try:
        dns.resolver.resolve(domain, "A", lifetime=3)
        return 1
    except Exception:
        return 0


def has_ns_record(url: str) -> int:
    """Return 1 if the domain has NS (name server) records."""
    if not _DNS_AVAILABLE:
        return -1
    domain = _extract_domain(url)
    try:
        dns.resolver.resolve(domain, "NS", lifetime=3)
        return 1
    except Exception:
        return 0


def registrar_suspicious(url: str) -> int:
    """Return 1 if the registrar name contains strings common in free/bulk registrars."""
    suspicious_registrars = {
        "freenom",
        "dot.tk",
        "namecheap",
        "godaddy",
        "publicdomainregistry",
    }
    domain = _extract_domain(url)
    data = _get_whois_data(domain)
    registrar = str(data.get("registrar", "")).lower()
    return int(any(s in registrar for s in suspicious_registrars))


def extract_domain_features(url: str, use_network: bool = False) -> dict:
    """
    Compute all domain-based features for a single URL.

    Parameters
    ----------
    url : str
        The raw URL string.
    use_network : bool
        When True, WHOIS and DNS lookups are performed.
        Set to False for offline / fast feature extraction.

    Returns
    -------
    dict
        Feature name -> numeric value mapping.
    """
    features = {
        "domain_length": domain_length(url),
        "has_suspicious_tld": has_suspicious_tld(url),
        "digit_in_domain": digit_in_domain(url),
        "hyphen_in_domain": hyphen_in_domain(url),
        "domain_token_count": domain_token_count(url),
        "is_ip_domain": is_ip_domain(url),
    }
    if use_network:
        features.update(
            {
                "domain_age_days": domain_age_days(url),
                "domain_expiry_days": domain_expiry_days(url),
                "whois_registered": whois_registered(url),
                "has_mx_record": has_mx_record(url),
                "has_a_record": has_a_record(url),
                "has_ns_record": has_ns_record(url),
                "registrar_suspicious": registrar_suspicious(url),
            }
        )
    return features
