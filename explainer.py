"""
SHAP Explainability
====================
Explains WHY the model flagged a URL as phishing or legitimate.
Shows which features contributed most to the prediction.
"""

import os
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # non-interactive backend for saving files
import matplotlib.pyplot as plt

try:
    import shap

    _SHAP_AVAILABLE = True
except ImportError:
    _SHAP_AVAILABLE = False


def explain_prediction(
    clf,
    scaler,
    vectorizer,
    feature_names: list,
    url: str,
    output_path: str = "data/processed/shap_explanation.png",
) -> dict:
    """
    Generate a SHAP waterfall explanation for a single URL prediction.

    Parameters
    ----------
    clf : fitted sklearn estimator (tree-based)
    scaler : fitted StandardScaler
    feature_names : list of str
    url : str
    output_path : str  path to save the explanation chart

    Returns
    -------
    dict
        {
          "url": str,
          "prediction": str,
          "confidence": float,
          "top_features": list of (feature_name, shap_value, raw_value),
          "chart_path": str
        }
    """
    from features.url_features import extract_url_features
    from features.domain_features import extract_domain_features
    from features.asn_features import extract_asn_features
    from services.reputation_service import extract_reputation_features
    from features.page_features import extract_page_features, fetch_html
    from features.content_features import extract_content_features
    from features.nlp_features import extract_raw_text
    from models.classifier import predict_url

    # Extract features
    feat = {}
    feat.update(extract_url_features(url))
    feat.update(extract_domain_features(url, use_network=True))
    feat.update(extract_asn_features(url, use_network=True))
    feat.update(extract_reputation_features(url, use_network=True))

    html = fetch_html(url)
    feat.update(extract_page_features(html, url))
    feat.update(extract_content_features(html, url))
    raw_text = extract_raw_text(html)

    # Separate numeric vs text features based on naming convention
    numeric_feature_names = [f for f in feature_names if not f.startswith("tfidf_")]

    row = np.array([[feat.get(f, 0.0) for f in numeric_feature_names]], dtype=float)
    row_scaled = scaler.transform(row)

    if vectorizer:
        row_tfidf = vectorizer.transform([raw_text]).toarray()
        row_final = np.hstack([row_scaled, row_tfidf])
    else:
        row_final = row_scaled

    # Prediction
    pred_result = predict_url(url, clf, scaler, vectorizer, feature_names)

    if not _SHAP_AVAILABLE:
        # Fallback: use feature importance if SHAP not installed
        return _fallback_explanation(clf, feature_names, row_final[0], pred_result)

    # SHAP explanation
    try:
        explainer = shap.TreeExplainer(clf)
        shap_values = explainer.shap_values(row_final)

        # For binary classifiers shap_values is a list [class0, class1]
        if isinstance(shap_values, list):
            sv = shap_values[1][0]  # class 1 = phishing
        else:
            sv = shap_values[0]

        # Build top features list
        feat_shap = sorted(
            zip(feature_names, sv, row_final[0]),
            key=lambda x: abs(x[1]),
            reverse=True,
        )
        top_features = feat_shap[:10]

        # Plot
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        _plot_shap_bar(top_features, pred_result, output_path)

        return {
            "url": url,
            "prediction": pred_result["prediction"],
            "confidence": pred_result["confidence"],
            "top_features": [
                {
                    "feature": f,
                    "shap_value": round(float(s), 4),
                    "raw_value": round(float(v), 4),
                }
                for f, s, v in top_features
            ],
            "chart_path": output_path,
        }

    except Exception as e:
        return _fallback_explanation(clf, feature_names, row_final[0], pred_result)


def _plot_shap_bar(top_features, pred_result, output_path):
    """Save a horizontal bar chart of SHAP values."""
    names = [f[0] for f in top_features][::-1]
    values = [f[1] for f in top_features][::-1]
    colors = ["#ff4060" if v > 0 else "#00e5a0" for v in values]

    fig, ax = plt.subplots(figsize=(9, 5))
    fig.patch.set_facecolor("#0d1117")
    ax.set_facecolor("#0d1117")

    bars = ax.barh(names, values, color=colors, height=0.6)

    ax.set_xlabel(
        "SHAP value  (positive = pushes toward PHISHING)", color="#6a8aaa", fontsize=9
    )
    ax.set_title(
        f"Why: {pred_result['prediction'].upper()}  "
        f"({pred_result['confidence']:.0%} confidence)\n{pred_result['url'][:70]}",
        color="#c8d8ec",
        fontsize=10,
        pad=12,
    )
    ax.tick_params(colors="#6a8aaa")
    ax.spines[:].set_color("#1e2d45")
    ax.axvline(0, color="#1e2d45", linewidth=1)

    for bar, val in zip(bars, values[::-1]):
        ax.text(
            val + (0.002 if val >= 0 else -0.002),
            bar.get_y() + bar.get_height() / 2,
            f"{val:+.3f}",
            va="center",
            ha="left" if val >= 0 else "right",
            color="#c8d8ec",
            fontsize=8,
        )

    plt.tight_layout()
    plt.savefig(
        output_path, dpi=140, bbox_inches="tight", facecolor=fig.get_facecolor()
    )
    plt.close()


def _fallback_explanation(clf, feature_names, raw_row, pred_result) -> dict:
    """Use feature importance * feature value when SHAP is unavailable."""
    if hasattr(clf, "feature_importances_"):
        importance = clf.feature_importances_
    else:
        importance = np.ones(len(feature_names))

    scores = importance * np.abs(raw_row)
    top_idx = np.argsort(scores)[::-1][:10]

    top_features = [
        {
            "feature": feature_names[i],
            "shap_value": round(float(scores[i]), 4),
            "raw_value": round(float(raw_row[i]), 4),
        }
        for i in top_idx
    ]

    return {
        "url": pred_result["url"],
        "prediction": pred_result["prediction"],
        "confidence": pred_result["confidence"],
        "top_features": top_features,
        "chart_path": None,
    }


def explain_batch(
    clf, scaler, feature_names, X_test, output_path="data/processed/shap_summary.png"
):
    """
    Generate a SHAP summary plot for the entire test set.
    Shows global feature importance across all predictions.
    """
    if not _SHAP_AVAILABLE:
        print("Install shap: pip install shap")
        return None

    try:
        explainer = shap.TreeExplainer(clf)
        shap_values = explainer.shap_values(X_test)

        if isinstance(shap_values, list):
            sv = shap_values[1]
        else:
            sv = shap_values

        fig, ax = plt.subplots(figsize=(10, 6))
        fig.patch.set_facecolor("#0d1117")

        shap.summary_plot(
            sv,
            X_test,
            feature_names=feature_names,
            plot_type="bar",
            show=False,
            color="#00e5ff",
        )

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        plt.savefig(output_path, dpi=140, bbox_inches="tight", facecolor="#0d1117")
        plt.close()
        return output_path

    except Exception as e:
        print(f"SHAP batch error: {e}")
        return None
