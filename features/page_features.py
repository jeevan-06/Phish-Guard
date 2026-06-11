"""
Page-Based Feature Extraction
==============================
Extracts features from the HTML content of a fetched web page.
All functions accept a BeautifulSoup object (or raw HTML string)
so page fetching can be handled separately and tested independently.
"""

import re
from urllib.parse import urlparse, urljoin

try:
    from bs4 import BeautifulSoup

    _BS4_AVAILABLE = True
except ImportError:
    _BS4_AVAILABLE = False

try:
    import requests

    _REQUESTS_AVAILABLE = True
except ImportError:
    _REQUESTS_AVAILABLE = False


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _to_soup(html_or_soup):
    """Accept either a raw HTML string or an existing BeautifulSoup object."""
    if not _BS4_AVAILABLE:
        raise ImportError("beautifulsoup4 is required for page-based features.")
    if isinstance(html_or_soup, str):
        return BeautifulSoup(html_or_soup, "html.parser")
    return html_or_soup


def fetch_html(url: str, timeout: int = 8) -> str:
    """
    Fetch the HTML content of a URL.

    Returns an empty string on any network / HTTP error so the rest
    of the pipeline degrades gracefully rather than crashing.
    """
    if not _REQUESTS_AVAILABLE:
        return ""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        )
    }
    try:
        resp = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
        resp.raise_for_status()
        return resp.text
    except Exception:
        return ""


# ---------------------------------------------------------------------------
# Individual feature functions
# ---------------------------------------------------------------------------


def redirect_count(url: str) -> int:
    """
    Return the number of HTTP redirects encountered when fetching the URL.
    Returns 0 when requests is unavailable or the fetch fails.
    """
    if not _REQUESTS_AVAILABLE:
        return 0
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        resp = requests.get(url, headers=headers, timeout=8, allow_redirects=True)
        return len(resp.history)
    except Exception:
        return 0


def iframe_count(html) -> int:
    """Count the number of <iframe> tags on the page."""
    soup = _to_soup(html)
    return len(soup.find_all("iframe"))


def external_links_ratio(html, base_url: str = "") -> float:
    """
    Return the ratio of external hyperlinks to total hyperlinks.
    A high ratio is a phishing indicator (content pulled from other domains).
    """
    soup = _to_soup(html)
    anchors = soup.find_all("a", href=True)
    if not anchors:
        return 0.0
    base_domain = urlparse(base_url).netloc if base_url else ""
    external = sum(
        1 for a in anchors if urlparse(a["href"]).netloc not in ("", base_domain)
    )
    return round(external / len(anchors), 4)


def favicon_external(html, base_url: str = "") -> int:
    """Return 1 if the favicon is loaded from a different domain than the page."""
    soup = _to_soup(html)
    base_domain = urlparse(base_url).netloc if base_url else ""
    # BS4 returns rel as a list; search all <link> tags for any icon rel value
    icon = None
    for tag in soup.find_all("link", href=True):
        rel = tag.get("rel", [])
        rel_str = " ".join(rel).lower() if isinstance(rel, list) else str(rel).lower()
        if "icon" in rel_str:
            icon = tag
            break
    if not icon:
        return 0
    href = icon["href"]
    # Relative hrefs are always same-domain
    if not href.startswith("http"):
        return 0
    favicon_domain = urlparse(href).netloc
    return int(bool(favicon_domain) and favicon_domain != base_domain)


def form_action_external(html, base_url: str = "") -> int:
    """
    Return 1 if any <form> action points to an external domain.
    Credential-harvesting pages often POST to attacker-controlled servers.
    """
    soup = _to_soup(html)
    base_domain = urlparse(base_url).netloc if base_url else ""
    for form in soup.find_all("form", action=True):
        action = form["action"]
        action_domain = urlparse(action).netloc
        if action_domain and action_domain != base_domain:
            return 1
    return 0


def script_count(html) -> int:
    """Count the number of <script> tags on the page."""
    soup = _to_soup(html)
    return len(soup.find_all("script"))


def external_script_ratio(html, base_url: str = "") -> float:
    """Return the ratio of externally-sourced scripts to total scripts."""
    soup = _to_soup(html)
    scripts = soup.find_all("script", src=True)
    if not scripts:
        return 0.0
    base_domain = urlparse(base_url).netloc if base_url else ""
    external = sum(
        1 for s in scripts if urlparse(s["src"]).netloc not in ("", base_domain)
    )
    return round(external / len(scripts), 4)


def has_password_field(html) -> int:
    """Return 1 if the page contains at least one password input field."""
    soup = _to_soup(html)
    return int(bool(soup.find("input", {"type": "password"})))


def anchor_tag_ratio(html) -> float:
    """
    Return the ratio of anchor tags with href='#' (null links) to all anchors.
    Phishing pages often use placeholder hrefs.
    """
    soup = _to_soup(html)
    all_anchors = soup.find_all("a")
    if not all_anchors:
        return 0.0
    null_hrefs = sum(1 for a in all_anchors if a.get("href", "").strip() in ("#", ""))
    return round(null_hrefs / len(all_anchors), 4)


def image_count(html) -> int:
    """Count the number of <img> tags on the page."""
    soup = _to_soup(html)
    return len(soup.find_all("img"))


def meta_tag_count(html) -> int:
    """Count the number of <meta> tags on the page."""
    soup = _to_soup(html)
    return len(soup.find_all("meta"))


def has_login_form(html) -> int:
    """
    Heuristic: return 1 if the page appears to contain a login form
    (password + text/email input in the same form).
    """
    soup = _to_soup(html)
    for form in soup.find_all("form"):
        has_pwd = form.find("input", {"type": "password"})
        has_text = form.find("input", {"type": re.compile(r"text|email", re.I)})
        if has_pwd and has_text:
            return 1
    return 0


def extract_page_features(html: str, url: str = "") -> dict:
    """
    Compute all page-based features from HTML content.

    Parameters
    ----------
    html : str
        Raw HTML string of the page. Pass an empty string when the page
        could not be fetched; all features will return safe zero/default values.
    url : str
        The original URL (used for external-domain comparisons).

    Returns
    -------
    dict
        Feature name -> numeric value mapping.
    """
    if not html:
        return {
            "iframe_count": 0,
            "external_links_ratio": 0.0,
            "favicon_external": 0,
            "form_action_external": 0,
            "script_count": 0,
            "external_script_ratio": 0.0,
            "has_password_field": 0,
            "anchor_tag_ratio": 0.0,
            "image_count": 0,
            "meta_tag_count": 0,
            "has_login_form": 0,
        }

    return {
        "iframe_count": iframe_count(html),
        "external_links_ratio": external_links_ratio(html, url),
        "favicon_external": favicon_external(html, url),
        "form_action_external": form_action_external(html, url),
        "script_count": script_count(html),
        "external_script_ratio": external_script_ratio(html, url),
        "has_password_field": has_password_field(html),
        "anchor_tag_ratio": anchor_tag_ratio(html),
        "image_count": image_count(html),
        "meta_tag_count": meta_tag_count(html),
        "has_login_form": has_login_form(html),
    }
