"""Integration tests for data loading, feature matrix building, and model pipeline."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np
import pandas as pd
import pytest

from utils.data_loader import (
    clean_dataset,
    build_feature_matrix,
    split_and_scale,
    generate_synthetic_dataset,
)
from models.classifier import train_all, evaluate_all, feature_importance


class TestCleanDataset:
    def _make_df(self):
        return pd.DataFrame(
            {
                "url": [
                    "https://google.com",
                    "http://evil.xyz/login",
                    "https://google.com",  # duplicate
                    None,  # null
                    "http://amazon.com",
                ],
                "label": ["legitimate", "phishing", "legitimate", "phishing", "0"],
            }
        )

    def test_drops_nulls(self):
        df = clean_dataset(self._make_df())
        assert df["url"].isna().sum() == 0

    def test_drops_duplicates(self):
        df = clean_dataset(self._make_df())
        assert df["url"].duplicated().sum() == 0

    def test_binary_labels(self):
        df = clean_dataset(self._make_df())
        assert set(df["label"].unique()).issubset({0, 1})


class TestGenerateSyntheticDataset:
    def test_shape(self):
        df = generate_synthetic_dataset(n_samples=200)
        assert len(df) == 200

    def test_columns(self):
        df = generate_synthetic_dataset(n_samples=100)
        assert "url" in df.columns
        assert "label" in df.columns

    def test_binary_labels(self):
        df = generate_synthetic_dataset(n_samples=100)
        assert set(df["label"].unique()).issubset({0, 1})

    def test_balanced(self):
        df = generate_synthetic_dataset(n_samples=200)
        counts = df["label"].value_counts()
        # Allow +/- 10% imbalance
        assert abs(counts[0] - counts[1]) <= 20


class TestBuildFeatureMatrix:
    def test_basic(self):
        df = pd.DataFrame(
            {
                "url": ["https://google.com", "http://evil.xyz/login"],
                "label": [0, 1],
            }
        )
        feat_df = build_feature_matrix(df, use_network=False, fetch_pages=False)
        assert len(feat_df) == 2
        assert "label" in feat_df.columns

    def test_numeric_features(self):
        df = pd.DataFrame(
            {
                "url": ["https://amazon.com", "http://amaz0n-secure.xyz/verify"],
                "label": [0, 1],
            }
        )
        feat_df = build_feature_matrix(df, use_network=False, fetch_pages=False)
        feature_cols = [c for c in feat_df.columns if c not in ("label", "url", "raw_text")]
        for col in feature_cols:
            assert pd.api.types.is_numeric_dtype(feat_df[col]), f"{col} not numeric"


class TestSplitAndScale:
    def test_shapes(self):
        df = generate_synthetic_dataset(n_samples=500)
        feat_df = build_feature_matrix(df, use_network=False, fetch_pages=False)
        X_train, X_test, y_train, y_test, feat_names, scaler, vectorizer = split_and_scale(feat_df)
        assert X_train.shape[0] + X_test.shape[0] == len(feat_df)
        assert X_train.shape[1] == X_test.shape[1]
        assert X_train.shape[1] == len(feat_names)

    def test_scaled_range(self):
        df = generate_synthetic_dataset(n_samples=500)
        feat_df = build_feature_matrix(df, use_network=False, fetch_pages=False)
        X_train, X_test, y_train, y_test, _, _, _ = split_and_scale(feat_df)
        # After StandardScaler, training set should have ~zero mean
        col_means = np.abs(X_train.mean(axis=0))
        assert col_means.mean() < 0.1, "Training data not zero-mean after scaling"


class TestFullPipeline:
    """End-to-end: synthetic data -> features -> train -> evaluate."""

    @pytest.fixture(scope="class")
    def pipeline_artifacts(self):
        df = generate_synthetic_dataset(n_samples=1000)
        df = clean_dataset(df)
        feat_df = build_feature_matrix(df, use_network=False, fetch_pages=False)
        X_train, X_test, y_train, y_test, feat_names, scaler, vectorizer = split_and_scale(feat_df)
        # Train only fast models for CI speed
        from sklearn.ensemble import RandomForestClassifier

        clf = RandomForestClassifier(n_estimators=50, random_state=42, n_jobs=-1)
        clf.fit(X_train, y_train)
        return clf, X_test, y_test, feat_names

    def test_accuracy_above_baseline(self, pipeline_artifacts):
        clf, X_test, y_test, _ = pipeline_artifacts
        from sklearn.metrics import accuracy_score

        acc = accuracy_score(y_test, clf.predict(X_test))
        assert acc > 0.6, f"Accuracy too low: {acc}"

    def test_feature_importance_returns_df(self, pipeline_artifacts):
        clf, _, _, feat_names = pipeline_artifacts
        imp_df = feature_importance(clf, feat_names)
        assert isinstance(imp_df, pd.DataFrame)
        assert "feature" in imp_df.columns
        assert "importance" in imp_df.columns
        assert len(imp_df) == len(feat_names)
