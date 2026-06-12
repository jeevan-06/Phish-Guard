"""
Data Loading and Preprocessing
================================
Handles raw dataset ingestion, cleaning, and preparation of the
feature matrix. All transformations are deterministic and logged
so the pipeline is fully reproducible.
"""

import os
import logging

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Column name constants
# ---------------------------------------------------------------------------

URL_COL = "url"
LABEL_COL = "label"  # 0 = legitimate, 1 = phishing
PHISHING_VALUES = {1, "phishing", "1", "bad", "malicious"}
LEGIT_VALUES = {0, "legitimate", "0", "good", "benign", "safe"}


# ---------------------------------------------------------------------------
# Dataset loading
# ---------------------------------------------------------------------------


def load_dataset(filepath: str) -> pd.DataFrame:
    """
    Load a CSV dataset and return a cleaned DataFrame with 'url' and 'label'
    columns where label is 0 (legit) or 1 (phishing).

    Parameters
    ----------
    filepath : str
        Path to the CSV file.

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame with columns: url (str), label (int).

    Raises
    ------
    FileNotFoundError
        When the file path does not exist.
    ValueError
        When required columns cannot be identified.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Dataset not found: {filepath}")

    df = pd.read_csv(filepath)
    logger.info("Loaded %d rows from %s", len(df), filepath)

    # Normalise column names to lowercase
    df.columns = [c.strip().lower() for c in df.columns]

    # Locate URL column
    url_candidates = ["url", "domain", "address", "link"]
    url_col = next((c for c in url_candidates if c in df.columns), None)
    if url_col is None:
        raise ValueError(
            f"Could not find URL column. Available columns: {list(df.columns)}"
        )
    df = df.rename(columns={url_col: URL_COL})

    # Locate label column
    label_candidates = ["label", "status", "class", "type", "phishing", "target"]
    label_col = next((c for c in label_candidates if c in df.columns), None)
    if label_col is None:
        raise ValueError(
            f"Could not find label column. Available columns: {list(df.columns)}"
        )
    df = df.rename(columns={label_col: LABEL_COL})

    # Keep only required columns
    df = df[[URL_COL, LABEL_COL]].copy()

    return df


# ---------------------------------------------------------------------------
# Cleaning
# ---------------------------------------------------------------------------


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply cleaning steps to a raw dataset DataFrame.

    Steps
    -----
    1. Drop rows with null URLs or labels.
    2. Normalise label to binary int (0 / 1).
    3. Drop duplicate URLs.
    4. Strip whitespace from URLs.

    Parameters
    ----------
    df : pd.DataFrame
        Raw DataFrame with 'url' and 'label' columns.

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame.
    """
    initial_count = len(df)

    # Drop nulls
    df = df.dropna(subset=[URL_COL, LABEL_COL])
    logger.info("Dropped %d rows with null values.", initial_count - len(df))

    # Strip URL whitespace
    df[URL_COL] = df[URL_COL].astype(str).str.strip()

    # Normalise labels
    def _normalise_label(val) -> int:
        val_lower = str(val).strip().lower()
        if val_lower in {str(v).lower() for v in PHISHING_VALUES}:
            return 1
        if val_lower in {str(v).lower() for v in LEGIT_VALUES}:
            return 0
        raise ValueError(f"Unrecognised label value: '{val}'")

    df[LABEL_COL] = df[LABEL_COL].apply(_normalise_label)

    # Drop duplicates
    before_dedup = len(df)
    df = df.drop_duplicates(subset=[URL_COL])
    logger.info("Dropped %d duplicate URLs.", before_dedup - len(df))

    # Remove obviously malformed URLs (no dot at all)
    df = df[df[URL_COL].str.contains(r"\.", regex=True)]

    logger.info(
        "Clean dataset: %d rows, %d phishing (%.1f%%)",
        len(df),
        df[LABEL_COL].sum(),
        100 * df[LABEL_COL].mean(),
    )

    return df.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Feature matrix construction
# ---------------------------------------------------------------------------


def build_feature_matrix(
    df: pd.DataFrame,
    use_network: bool = False,
    fetch_pages: bool = False,
) -> pd.DataFrame:
    """
    Extract all features for every URL in *df* and return a feature DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame containing at least a 'url' column.
    use_network : bool
        Enable WHOIS / DNS lookups (slow; requires internet access).
    fetch_pages : bool
        Enable live page fetching for page- and content-based features
        (slow; requires internet access).

    Returns
    -------
    pd.DataFrame
        One row per URL with all numeric features plus 'label'.
    """
    from features.url_features import extract_url_features
    from features.domain_features import extract_domain_features
    from features.page_features import extract_page_features, fetch_html
    from features.content_features import extract_content_features
    from features.asn_features import extract_asn_features
    from services.reputation_service import extract_reputation_features
    from features.nlp_features import extract_raw_text

    records = []
    total = len(df)

    for idx, row in df.iterrows():
        url = row[URL_COL]
        label = row.get(LABEL_COL, -1)

        feat = {}
        feat.update(extract_url_features(url))
        feat.update(extract_domain_features(url, use_network=use_network))
        feat.update(extract_asn_features(url, use_network=use_network))
        feat.update(extract_reputation_features(url, use_network=use_network))

        if fetch_pages:
            html = fetch_html(url)
            feat.update(extract_page_features(html, url))
            feat.update(extract_content_features(html, url))
            feat["raw_text"] = extract_raw_text(html)
        else:
            feat.update(extract_page_features("", url))
            feat.update(extract_content_features("", url))
            # Fallback: extract pseudo-text from the URL string
            pseudo_text = url.replace("/", " ").replace("-", " ").replace(".", " ").replace("http", "").replace("https", "").replace("www", "")
            feat["raw_text"] = pseudo_text

        feat[LABEL_COL] = label
        feat[URL_COL] = url
        records.append(feat)

        if (idx + 1) % 500 == 0:
            logger.info("Processed %d / %d URLs …", idx + 1, total)

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Train / test split + scaling
# ---------------------------------------------------------------------------


def split_and_scale(
    feature_df: pd.DataFrame,
    test_size: float = 0.2,
    random_state: int = 42,
):
    """
    Split the feature DataFrame into train and test sets, apply TfidfVectorizer
    to 'raw_text' column, and apply StandardScaler to numeric features.
    """
    from sklearn.feature_extraction.text import TfidfVectorizer
    from features.nlp_features import get_tfidf_config
    import numpy as np

    df_train, df_test = train_test_split(
        feature_df, test_size=test_size, random_state=random_state, stratify=feature_df[LABEL_COL]
    )

    y_train = df_train[LABEL_COL].values.astype(int)
    y_test = df_test[LABEL_COL].values.astype(int)

    drop_cols = {LABEL_COL, URL_COL, "raw_text"}
    numeric_cols = [c for c in feature_df.columns if c not in drop_cols]

    X_num_train = df_train[numeric_cols].values.astype(float)
    X_num_test = df_test[numeric_cols].values.astype(float)

    scaler = StandardScaler()
    X_num_train = scaler.fit_transform(X_num_train)
    X_num_test = scaler.transform(X_num_test)

    feature_names = list(numeric_cols)
    vectorizer = None

    if "raw_text" in feature_df.columns:
        logger.info("Applying TF-IDF vectorization to raw text...")
        vectorizer = TfidfVectorizer(**get_tfidf_config())
        
        # Fit on train, transform test
        text_train = df_train["raw_text"].fillna("").astype(str).tolist()
        text_test = df_test["raw_text"].fillna("").astype(str).tolist()
        
        X_tfidf_train = vectorizer.fit_transform(text_train).toarray()
        X_tfidf_test = vectorizer.transform(text_test).toarray()
        
        # Append feature names
        tfidf_names = [f"tfidf_{w}" for w in vectorizer.get_feature_names_out()]
        feature_names.extend(tfidf_names)
        
        # Concatenate horizontally
        X_train = np.hstack([X_num_train, X_tfidf_train])
        X_test = np.hstack([X_num_test, X_tfidf_test])
    else:
        X_train = X_num_train
        X_test = X_num_test

    logger.info(
        "Split: %d train / %d test | total features: %d",
        len(X_train),
        len(X_test),
        len(feature_names),
    )

    return X_train, X_test, y_train, y_test, feature_names, scaler, vectorizer


# ---------------------------------------------------------------------------
# Synthetic dataset generator (used when no real dataset is present)
# ---------------------------------------------------------------------------


def generate_synthetic_dataset(
    n_samples: int = 5000, random_state: int = 42
) -> pd.DataFrame:
    """
    Generate a synthetic labelled URL dataset for local testing.

    The generator creates URLs with statistical properties inspired by
    published phishing research so that feature extraction and model
    training can be validated end-to-end without network access.

    Parameters
    ----------
    n_samples : int
        Total number of URL samples to generate (split 50/50).
    random_state : int
        Random seed.

    Returns
    -------
    pd.DataFrame
        DataFrame with 'url' and 'label' columns.
    """
    rng = np.random.default_rng(random_state)
    half = n_samples // 2
    records = []

    # --- Legitimate URLs ---
    legit_domains = [
        "google.com",
        "amazon.com",
        "facebook.com",
        "wikipedia.org",
        "github.com",
        "stackoverflow.com",
        "linkedin.com",
        "twitter.com",
        "youtube.com",
        "reddit.com",
        "netflix.com",
        "apple.com",
        "microsoft.com",
        "bbc.co.uk",
        "nytimes.com",
    ]
    paths = [
        "",
        "/about",
        "/products/new-arrivals",
        "/services/consulting",
        "/contact-us/support",
        "/blog/article-1234",
        "/news/technology",
        "/faq/questions",
        "/support/helpdesk",
        "/login",
        "/category/subcategory/item",
        "/articles/cybersecurity/what-is-phishing",
        "/docs/api/v1/endpoints",
        "/user/profile/settings",
    ]

    for _ in range(half):
        domain = rng.choice(legit_domains)
        path = rng.choice(paths)
        scheme = "https://"
        # Add random query param to ensure uniqueness and prevent drop_duplicates from removing them
        rnd_query = f"?ref={rng.integers(1000, 9999)}" if rng.random() < 0.5 else ""
        records.append({"url": f"{scheme}{domain}{path}{rnd_query}", "label": 0})

    # --- Phishing URLs ---
    phishing_tlds = [".xyz", ".tk", ".ml", ".top", ".click", ".work"]
    phishing_paths = [
        "/login",
        "/secure",
        "/verify",
        "/account/update",
        "/signin",
        "/confirm",
        "/banking/login",
        "/paypal/verify",
    ]
    chars = "abcdefghijklmnopqrstuvwxyz0123456789"

    for _ in range(n_samples - half):
        domain_len = rng.integers(8, 24)
        domain = "".join(rng.choice(list(chars), size=domain_len))
        tld = rng.choice(phishing_tlds)
        path = rng.choice(phishing_paths)
        scheme = rng.choice(["http://", "https://"])
        # Occasionally embed a brand name or add suspicious elements
        if rng.random() < 0.3:
            brand = rng.choice(["paypal", "amazon", "apple", "google"])
            domain = brand + "-" + domain[:8]
        if rng.random() < 0.2:
            path += f"?id={rng.integers(1000, 9999)}&token={''.join(rng.choice(list(chars), size=16))}"
        records.append({"url": f"{scheme}{domain}{tld}{path}", "label": 1})

    df = (
        pd.DataFrame(records)
        .sample(frac=1, random_state=random_state)
        .reset_index(drop=True)
    )
    logger.info("Generated synthetic dataset: %d samples.", len(df))
    return df
