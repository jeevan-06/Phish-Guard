"""
NLP Content Analysis Features
=============================
Provides utilities to extract clean text from HTML for TF-IDF vectorization.
The actual TfidfVectorizer fitting and transform happens in data_loader.py
to prevent data leakage during train/test splits.
"""

import re
import logging
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


def extract_raw_text(html_content: str) -> str:
    """
    Extract clean, visible text from an HTML document.
    Removes scripts, styles, and extra whitespace.
    
    Parameters
    ----------
    html_content : str
        Raw HTML source.
        
    Returns
    -------
    str
        Space-separated lowercase tokens from the visible text.
    """
    if not html_content or not isinstance(html_content, str):
        return ""

    try:
        soup = BeautifulSoup(html_content, "html.parser")

        # Remove hidden and non-text elements
        for script in soup(["script", "style", "noscript", "meta", "link", "head", "title"]):
            script.decompose()

        # Extract text
        text = soup.get_text(separator=" ", strip=True)

        # Basic normalization: lower case, remove punctuation, keep alphanumeric
        text = text.lower()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()

        return text
    except Exception as e:
        logger.debug("Failed to extract raw text: %s", str(e))
        return ""


def get_tfidf_config() -> dict:
    """
    Returns the optimal configuration parameters for the TfidfVectorizer.
    """
    return {
        "max_features": 20,
        "stop_words": "english",
        "ngram_range": (1, 2),
        "lowercase": True,
        "min_df": 2,
    }
