"""
Feature Extraction Utilities
=============================
Combines features from the URL, Domain, Page, and Content extractors
into a single dictionary without circular imports.
"""

from features.url_features import extract_url_features
from features.domain_features import extract_domain_features
from features.page_features import extract_page_features
from features.content_features import extract_content_features


def get_all_features(
    url: str, html_content: str = "", use_network: bool = False
) -> dict:
    """
    Extract all 52 features for a given URL.

    Parameters
    ----------
    url : str
        The URL to analyze.
    html_content : str
        The HTML content of the page (if available).
    use_network : bool
        Whether to perform live DNS/WHOIS lookups.

    Returns
    -------
    dict
        Combined feature dictionary.
    """
    feat = {}
    feat.update(extract_url_features(url))
    feat.update(extract_domain_features(url, use_network=use_network))
    feat.update(extract_page_features(html_content, url))
    feat.update(extract_content_features(html_content, url))
    return feat
