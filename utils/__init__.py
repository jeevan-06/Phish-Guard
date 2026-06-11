"""Utility package for phishing detection pipeline."""

from .data_loader import (
    load_dataset,
    clean_dataset,
    build_feature_matrix,
    split_and_scale,
    generate_synthetic_dataset,
)

__all__ = [
    "load_dataset",
    "clean_dataset",
    "build_feature_matrix",
    "split_and_scale",
    "generate_synthetic_dataset",
]
