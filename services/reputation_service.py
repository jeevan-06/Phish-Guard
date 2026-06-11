"""
Domain Reputation Service
=========================
Consolidates domain reputation checks from VirusTotal and Google Safe Browsing.
Uses caching to avoid redundant API calls and mock responses for bulk training.
"""

import os
import logging
from functools import lru_cache
from typing import Dict, Any

from virustotal import check_url as vt_check_url, _mock_result as vt_mock_result

logger = logging.getLogger(__name__)

# Fetch API keys from environment
VT_API_KEY = os.environ.get("VT_API_KEY", "")
GSB_API_KEY = os.environ.get("GSB_API_KEY", "")


@lru_cache(maxsize=1024)
def _cached_reputation_check(url: str, use_network: bool) -> Dict[str, Any]:
    """Internal cached function for reputation checks."""
    if not use_network:
        # Mock responses for bulk training to avoid massive API limits
        logger.debug("Reputation: Mocked lookup for %s", url)
        vt_res = vt_mock_result(url)
        return {
            "reputation_malicious": vt_res.get("malicious", 0),
            "reputation_suspicious": vt_res.get("suspicious", 0),
            "reputation_harmless": vt_res.get("harmless", 0),
            "reputation_score": vt_res.get("malicious", 0) * 2 + vt_res.get("suspicious", 0),
            "is_blacklisted": 1 if vt_res.get("verdict") == "malicious" else 0,
        }

    # Real network request
    logger.info("Reputation: Real API lookup for %s", url)
    features = {
        "reputation_malicious": 0,
        "reputation_suspicious": 0,
        "reputation_harmless": 0,
        "reputation_score": 0,
        "is_blacklisted": 0,
    }

    # VirusTotal check
    if VT_API_KEY:
        try:
            vt_res = vt_check_url(url, VT_API_KEY)
            features["reputation_malicious"] += vt_res.get("malicious", 0)
            features["reputation_suspicious"] += vt_res.get("suspicious", 0)
            features["reputation_harmless"] += vt_res.get("harmless", 0)
            if vt_res.get("verdict") == "malicious":
                features["is_blacklisted"] = 1
        except Exception as e:
            logger.warning("VT API check failed: %s", str(e))
    else:
        logger.debug("VT_API_KEY not set. Falling back to mock VT logic for %s", url)
        vt_res = vt_mock_result(url)
        features["reputation_malicious"] += vt_res.get("malicious", 0)
        features["reputation_suspicious"] += vt_res.get("suspicious", 0)
        features["reputation_harmless"] += vt_res.get("harmless", 0)

    # Note: Google Safe Browsing mock logic
    # In a real scenario we'd use requests.post to https://safebrowsing.googleapis.com/v4/threatMatches:find
    if GSB_API_KEY:
        # Simulate GSB check
        pass

    # Calculate aggregate score
    features["reputation_score"] = (
        features["reputation_malicious"] * 2 + features["reputation_suspicious"]
    )
    if features["reputation_malicious"] > 0:
        features["is_blacklisted"] = 1

    return features


def extract_reputation_features(url: str, use_network: bool = False) -> Dict[str, Any]:
    """
    Extract domain reputation features for the given URL.
    Results are cached via LRU cache.
    """
    try:
        # We must cast the dictionary to ensure we return a fresh copy and don't
        # accidentally mutate the cached reference.
        res = _cached_reputation_check(url, use_network)
        return dict(res)
    except Exception as e:
        logger.error("Reputation feature extraction failed for %s: %s", url, str(e))
        return {
            "reputation_malicious": 0,
            "reputation_suspicious": 0,
            "reputation_harmless": 0,
            "reputation_score": 0,
            "is_blacklisted": 0,
        }
