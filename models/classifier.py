"""
Model Building and Evaluation
===============================
Trains, evaluates, and persists multiple ML classifiers.
Provides a unified interface so new algorithms can be added
by appending to CLASSIFIERS without changing any other code.
"""

import logging
import os
from typing import Dict, Any, List, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
)
from sklearn.model_selection import cross_val_score

try:
    from xgboost import XGBClassifier

    _XGB_AVAILABLE = True
except ImportError:
    _XGB_AVAILABLE = False

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Classifier registry
# ---------------------------------------------------------------------------


def _build_classifiers() -> Dict[str, Any]:
    """Return a dict of classifier name -> unfitted sklearn estimator."""
    clfs = {
        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            random_state=42,
            n_jobs=-1,
            class_weight="balanced",
        ),
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            C=1.0,
            solver="lbfgs",
            random_state=42,
            class_weight="balanced",
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=150,
            learning_rate=0.1,
            max_depth=5,
            random_state=42,
        ),
        "SVM": SVC(
            kernel="rbf",
            C=1.0,
            probability=True,
            random_state=42,
        ),
    }
    if _XGB_AVAILABLE:
        clfs["XGBoost"] = XGBClassifier(
            n_estimators=200,
            learning_rate=0.1,
            max_depth=6,
            use_label_encoder=False,
            eval_metric="logloss",
            random_state=42,
            n_jobs=-1,
        )
    return clfs


# ---------------------------------------------------------------------------
# Training
# ---------------------------------------------------------------------------


def train_all(
    X_train: np.ndarray,
    y_train: np.ndarray,
    cv_folds: int = 5,
) -> Dict[str, Any]:
    """
    Fit all registered classifiers on the training data.

    Parameters
    ----------
    X_train : np.ndarray
        Scaled training feature matrix.
    y_train : np.ndarray
        Binary training labels.
    cv_folds : int
        Number of cross-validation folds for reporting.

    Returns
    -------
    dict
        Mapping of classifier name -> fitted estimator.
    """
    classifiers = _build_classifiers()
    fitted = {}

    for name, clf in classifiers.items():
        logger.info("Training %s …", name)
        clf.fit(X_train, y_train)
        cv_scores = cross_val_score(
            clf, X_train, y_train, cv=cv_folds, scoring="f1", n_jobs=-1
        )
        logger.info("%s CV F1: %.4f ± %.4f", name, cv_scores.mean(), cv_scores.std())
        fitted[name] = clf

    return fitted


def train_single(
    clf,
    X_train: np.ndarray,
    y_train: np.ndarray,
) -> Any:
    """Fit a single classifier and return it."""
    clf.fit(X_train, y_train)
    return clf


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------


def evaluate(
    clf,
    X_test: np.ndarray,
    y_test: np.ndarray,
    name: str = "Model",
) -> Dict[str, Any]:
    """
    Compute evaluation metrics for a fitted classifier.

    Parameters
    ----------
    clf : sklearn estimator
        Fitted classifier.
    X_test : np.ndarray
        Scaled test feature matrix.
    y_test : np.ndarray
        Binary test labels.
    name : str
        Human-readable name for logging.

    Returns
    -------
    dict
        Metric name -> value mapping.
    """
    y_pred = clf.predict(X_test)
    y_prob = (
        clf.predict_proba(X_test)[:, 1]
        if hasattr(clf, "predict_proba")
        else np.zeros(len(y_test))
    )

    metrics = {
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_test, y_pred, zero_division=0), 4),
        "f1": round(f1_score(y_test, y_pred, zero_division=0), 4),
        "roc_auc": round(roc_auc_score(y_test, y_prob), 4) if y_prob.any() else 0.0,
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
    }

    logger.info(
        "[%s] Acc=%.4f  P=%.4f  R=%.4f  F1=%.4f  AUC=%.4f",
        name,
        metrics["accuracy"],
        metrics["precision"],
        metrics["recall"],
        metrics["f1"],
        metrics["roc_auc"],
    )
    return metrics


def evaluate_all(
    fitted: Dict[str, Any],
    X_test: np.ndarray,
    y_test: np.ndarray,
) -> pd.DataFrame:
    """
    Evaluate all fitted classifiers and return a comparison DataFrame.

    Parameters
    ----------
    fitted : dict
        Name -> fitted estimator mapping from ``train_all``.
    X_test : np.ndarray
        Scaled test feature matrix.
    y_test : np.ndarray
        Binary test labels.

    Returns
    -------
    pd.DataFrame
        One row per model with accuracy, precision, recall, f1, roc_auc.
    """
    rows = []
    for name, clf in fitted.items():
        m = evaluate(clf, X_test, y_test, name=name)
        rows.append(
            {
                "model": name,
                "accuracy": m["accuracy"],
                "precision": m["precision"],
                "recall": m["recall"],
                "f1": m["f1"],
                "roc_auc": m["roc_auc"],
            }
        )
    return pd.DataFrame(rows).sort_values("f1", ascending=False).reset_index(drop=True)


def best_model(results_df: pd.DataFrame, fitted: Dict[str, Any]) -> Tuple[str, Any]:
    """Return the (name, estimator) of the top-ranked model by F1."""
    best_name = results_df.iloc[0]["model"]
    return best_name, fitted[best_name]


# ---------------------------------------------------------------------------
# Feature importance
# ---------------------------------------------------------------------------


def feature_importance(clf, feature_names: List[str]) -> pd.DataFrame:
    """
    Return a DataFrame of feature importances sorted descending.
    Works for tree-based models; returns an empty DataFrame otherwise.
    """
    if hasattr(clf, "feature_importances_"):
        imp = clf.feature_importances_
    elif hasattr(clf, "coef_"):
        imp = np.abs(clf.coef_[0])
    else:
        return pd.DataFrame(columns=["feature", "importance"])

    df = pd.DataFrame({"feature": feature_names, "importance": imp})
    return df.sort_values("importance", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------


def save_model(
    clf, scaler, vectorizer, feature_names: List[str], output_dir: str = "models"
) -> str:
    """
    Persist a fitted classifier, scaler, vectorizer, and feature name list to disk.

    Parameters
    ----------
    clf : sklearn estimator
    scaler : StandardScaler
    vectorizer : TfidfVectorizer or None
    feature_names : list of str
    output_dir : str

    Returns
    -------
    str
        Path to the saved model bundle.
    """
    os.makedirs(output_dir, exist_ok=True)
    bundle = {
        "classifier": clf,
        "scaler": scaler,
        "vectorizer": vectorizer,
        "feature_names": feature_names,
    }
    path = os.path.join(output_dir, "phishing_detector.pkl")
    joblib.dump(bundle, path)
    logger.info("Model saved to %s", path)
    return path


def load_model(model_path: str) -> Tuple[Any, Any, List[str]]:
    """
    Load a previously saved model bundle.

    Returns
    -------
    tuple
        (classifier, scaler, vectorizer, feature_names)
    """
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found: {model_path}")
    bundle = joblib.load(model_path)
    return bundle["classifier"], bundle["scaler"], bundle.get("vectorizer"), bundle["feature_names"]


# ---------------------------------------------------------------------------
# Single-URL prediction
# ---------------------------------------------------------------------------


def predict_url(url: str, clf, scaler, vectorizer, feature_names: List[str], fast_mode: bool = False) -> Dict[str, Any]:
    """
    Predict whether a single URL is phishing or legitimate.

    Parameters
    ----------
    url : str
        Raw URL string.
    clf : fitted estimator
    scaler : fitted StandardScaler
    vectorizer: fitted TfidfVectorizer
    feature_names : list of str
    fast_mode : bool
        If True, disables network lookups (WHOIS, DNS, HTML fetch) for speed.

    Returns
    -------
    dict
        {"url": ..., "prediction": "phishing"|"legitimate", "confidence": float}
    """
    from features.url_features import extract_url_features
    from features.domain_features import extract_domain_features
    from features.asn_features import extract_asn_features
    from services.reputation_service import extract_reputation_features
    from features.page_features import extract_page_features, fetch_html
    from features.content_features import extract_content_features
    from features.nlp_features import extract_raw_text

    feat = {}
    feat.update(extract_url_features(url))
    feat.update(extract_domain_features(url, use_network=not fast_mode))
    feat.update(extract_asn_features(url, use_network=not fast_mode))
    feat.update(extract_reputation_features(url, use_network=not fast_mode))
    
    html = "" if fast_mode else fetch_html(url)
    feat.update(extract_page_features(html, url))
    feat.update(extract_content_features(html, url))
    
    raw_text = extract_raw_text(html)

    # Exclude tfidf features from numeric transformation
    numeric_feature_names = [f for f in feature_names if not f.startswith("tfidf_")]
    
    row = np.array([[feat.get(f, 0.0) for f in numeric_feature_names]], dtype=float)
    row_scaled = scaler.transform(row)
    
    if vectorizer:
        row_tfidf = vectorizer.transform([raw_text]).toarray()
        row_final = np.hstack([row_scaled, row_tfidf])
    else:
        row_final = row_scaled

    pred = clf.predict(row_final)[0]
    prob = (
        clf.predict_proba(row_final)[0][1]
        if hasattr(clf, "predict_proba")
        else float(pred)
    )

    return {
        "url": url,
        "prediction": "phishing" if pred == 1 else "legitimate",
        "confidence": round(float(prob), 4),
    }
