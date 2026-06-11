"""
Content-Based Feature Extraction
==================================
Extracts semantic and textual features from the visible page content
and HTML source. Focuses on linguistic and structural signals that
distinguish phishing pages from legitimate ones.
"""

import re

try:
    from bs4 import BeautifulSoup

    _BS4_AVAILABLE = True
except ImportError:
    _BS4_AVAILABLE = False


# ---------------------------------------------------------------------------
# Phishing keyword banks
# ---------------------------------------------------------------------------

_URGENCY_KEYWORDS = {
    "urgent",
    "immediately",
    "verify",
    "suspend",
    "confirm",
    "limited",
    "expire",
    "update",
    "account",
    "warning",
    "alert",
    "unusual",
    "unauthorized",
    "locked",
    "required",
    "action",
    "click here",
}

_BRAND_KEYWORDS = {
    "paypal",
    "amazon",
    "apple",
    "google",
    "microsoft",
    "facebook",
    "netflix",
    "instagram",
    "twitter",
    "bank",
    "ebay",
    "chase",
    "wellsfargo",
    "citibank",
    "barclays",
    "hsbc",
    "irs",
    "gov",
}

_SECURITY_KEYWORDS = {
    "secure",
    "security",
    "safe",
    "official",
    "verify",
    "login",
    "sign in",
    "password",
    "username",
    "credential",
    "authenticate",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _to_soup(html_or_soup):
    if not _BS4_AVAILABLE:
        raise ImportError("beautifulsoup4 is required for content-based features.")
    if isinstance(html_or_soup, str):
        return BeautifulSoup(html_or_soup, "html.parser")
    return html_or_soup


def _get_visible_text(html) -> str:
    """Extract all visible text from the HTML, lowercased."""
    soup = _to_soup(html)
    for tag in soup(["script", "style", "noscript", "head"]):
        tag.decompose()
    return soup.get_text(" ", strip=True).lower()


# ---------------------------------------------------------------------------
# Individual feature functions
# ---------------------------------------------------------------------------


def page_title(html) -> str:
    """Return the page <title> text, or empty string if absent."""
    soup = _to_soup(html)
    title_tag = soup.find("title")
    return title_tag.get_text(strip=True) if title_tag else ""


def title_length(html) -> int:
    """Return the character length of the page title."""
    return len(page_title(html))


def title_brand_mismatch(html, url: str = "") -> int:
    """
    Return 1 if a known brand keyword appears in the title but the URL's
    netloc does not contain that brand (classic spoofing pattern).
    """
    title = page_title(html).lower()
    try:
        from urllib.parse import urlparse

        netloc = urlparse(url).netloc.lower()
    except Exception:
        netloc = url.lower()

    for brand in _BRAND_KEYWORDS:
        if brand in title and brand not in netloc:
            return 1
    return 0


def urgency_keyword_count(html) -> int:
    """Count the number of urgency/phishing keywords in the visible page text."""
    text = _get_visible_text(html)
    return sum(1 for kw in _URGENCY_KEYWORDS if kw in text)


def security_keyword_count(html) -> int:
    """Count the number of security-related keywords in the visible page text."""
    text = _get_visible_text(html)
    return sum(1 for kw in _SECURITY_KEYWORDS if kw in text)


def brand_keyword_count(html) -> int:
    """Count the number of recognisable brand names in the visible page text."""
    text = _get_visible_text(html)
    return sum(1 for kw in _BRAND_KEYWORDS if kw in text)


def word_count(html) -> int:
    """Return the total number of words in the visible page text."""
    text = _get_visible_text(html)
    return len(text.split())


def text_to_html_ratio(html) -> float:
    """
    Return the ratio of visible text characters to total HTML characters.
    Low ratio may indicate hidden content or heavy obfuscation.
    """
    if not html:
        return 0.0
    text = _get_visible_text(html)
    return round(len(text) / max(len(html), 1), 4)


def has_copyright(html) -> int:
    """Return 1 if a copyright notice is found in the page text."""
    text = _get_visible_text(html)
    return int("©" in text or "copyright" in text)


def has_terms_of_service(html) -> int:
    """Return 1 if terms-of-service / privacy-policy links appear on the page."""
    soup = _to_soup(html)
    text = soup.get_text(" ", strip=True).lower()
    return int(
        "terms of service" in text
        or "terms & conditions" in text
        or "privacy policy" in text
    )


def mailto_count(html) -> int:
    """Count the number of mailto: links on the page."""
    soup = _to_soup(html)
    return sum(
        1
        for a in soup.find_all("a", href=True)
        if a["href"].lower().startswith("mailto:")
    )


def hidden_element_count(html) -> int:
    """
    Count elements with display:none or visibility:hidden styles.
    Phishing pages often hide content from the user.
    """
    soup = _to_soup(html)
    hidden_style_pattern = re.compile(
        r"display\s*:\s*none|visibility\s*:\s*hidden", re.I
    )
    count = 0
    for tag in soup.find_all(style=True):
        if hidden_style_pattern.search(tag.get("style", "")):
            count += 1
    # Also check hidden attribute
    count += len(soup.find_all(hidden=True))
    return count


def obfuscated_script_count(html) -> int:
    """
    Count <script> blocks that contain common obfuscation patterns
    (eval, unescape, fromCharCode, atob).
    """
    soup = _to_soup(html)
    obfuscation_pattern = re.compile(
        r"\beval\b|\bunescape\b|\bfromCharCode\b|\batob\b", re.I
    )
    count = 0
    for script in soup.find_all("script"):
        if script.string and obfuscation_pattern.search(script.string):
            count += 1
    return count


def extract_content_features(html: str, url: str = "") -> dict:
    """
    Compute all content-based features from HTML content.

    Parameters
    ----------
    html : str
        Raw HTML string of the page.
    url : str
        The original URL (used for brand-mismatch check).

    Returns
    -------
    dict
        Feature name -> numeric value mapping.
    """
    if not html:
        return {
            "title_length": 0,
            "title_brand_mismatch": 0,
            "urgency_keyword_count": 0,
            "security_keyword_count": 0,
            "brand_keyword_count": 0,
            "word_count": 0,
            "text_to_html_ratio": 0.0,
            "has_copyright": 0,
            "has_terms_of_service": 0,
            "mailto_count": 0,
            "hidden_element_count": 0,
            "obfuscated_script_count": 0,
        }

    return {
        "title_length": title_length(html),
        "title_brand_mismatch": title_brand_mismatch(html, url),
        "urgency_keyword_count": urgency_keyword_count(html),
        "security_keyword_count": security_keyword_count(html),
        "brand_keyword_count": brand_keyword_count(html),
        "word_count": word_count(html),
        "text_to_html_ratio": text_to_html_ratio(html),
        "has_copyright": has_copyright(html),
        "has_terms_of_service": has_terms_of_service(html),
        "mailto_count": mailto_count(html),
        "hidden_element_count": hidden_element_count(html),
        "obfuscated_script_count": obfuscated_script_count(html),
    }
