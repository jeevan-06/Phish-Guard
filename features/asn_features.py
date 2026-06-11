"""
ASN Feature Extraction
======================
Extracts Autonomous System Number (ASN) intelligence using ipwhois.
Includes stable deterministic hashing for categorical text features so
they can be consumed by tree-based machine learning models.
"""

import socket
import logging
import hashlib
from urllib.parse import urlparse

try:
    from ipwhois import IPWhois
    _IPWHOIS_AVAILABLE = True
except ImportError:
    _IPWHOIS_AVAILABLE = False

logger = logging.getLogger(__name__)


def _stable_hash(val: str, bins: int = 10000) -> int:
    """
    Produce a deterministic integer hash from a string.
    This allows tree-based models to split on categorical features
    without requiring one-hot encoding or storing large label encoders.
    """
    if not val:
        return 0
    val_str = str(val).strip().lower()
    hash_hex = hashlib.md5(val_str.encode("utf-8")).hexdigest()
    # Convert hex to integer and map to fixed number of bins
    return int(hash_hex, 16) % bins


def extract_asn_features(url: str, use_network: bool = False) -> dict:
    """
    Extract ASN intelligence for the domain parsed from the given URL.
    
    If use_network is False, returns mock values or 0 to avoid
    API throttling during bulk processing (e.g. initial dataset generation).
    
    Parameters
    ----------
    url : str
        The raw URL.
    use_network : bool
        Whether to perform real DNS/ipwhois lookups.
        
    Returns
    -------
    dict
        Numerical features representing ASN intelligence.
    """
    features = {
        "has_asn": 0,
        "asn_number": 0,
        "asn_country_hash": 0,
        "asn_org_hash": 0,
        "asn_provider_hash": 0,
    }

    parsed = urlparse(url)
    domain = parsed.netloc or parsed.path.split("/")[0]
    
    # Clean domain
    if ":" in domain:
        domain = domain.split(":")[0]
        
    if not domain or not _IPWHOIS_AVAILABLE:
        return features

    if not use_network:
        # Mocked values during bulk training to avoid massive rate limits.
        # We simulate that it succeeded but hash the domain so the mock
        # isn't uniform.
        features["has_asn"] = 1
        features["asn_number"] = _stable_hash(domain, bins=50000)
        features["asn_country_hash"] = _stable_hash("US")
        features["asn_org_hash"] = _stable_hash("Mock Org")
        features["asn_provider_hash"] = _stable_hash("Mock Provider")
        return features

    # Real network lookup
    try:
        ip = socket.gethostbyname(domain)
        obj = IPWhois(ip)
        res = obj.lookup_rdap(depth=1)
        
        asn = res.get("asn", "0")
        asn_country = res.get("asn_country_code", "")
        asn_org = res.get("asn_description", "")
        provider = res.get("network", {}).get("name", "")
        
        features["has_asn"] = 1
        try:
            features["asn_number"] = int(asn) if asn and str(asn).isdigit() else _stable_hash(asn)
        except ValueError:
            features["asn_number"] = 0
            
        features["asn_country_hash"] = _stable_hash(asn_country)
        features["asn_org_hash"] = _stable_hash(asn_org)
        features["asn_provider_hash"] = _stable_hash(provider)
    except Exception as e:
        logger.debug("ASN extraction failed for %s: %s", domain, str(e))
        pass

    return features
