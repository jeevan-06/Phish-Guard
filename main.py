"""
Phishing Domain Detection — Main Pipeline
==========================================
Entry point for training, evaluation, and single-URL prediction.

Usage
-----
# Train on synthetic data (no dataset file needed)
python main.py --mode train

# Train on a real CSV dataset
python main.py --mode train --dataset data/raw/phishing_dataset.csv

# Predict a single URL
python main.py --mode predict --url "http://paypal-secure.xyz/login"

# Run the full pipeline and save results
python main.py --mode train --output-dir models/
"""

import argparse
import logging
import os
import sys

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Argument parsing
# ---------------------------------------------------------------------------


def _parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Phishing Domain Detection Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--mode",
        choices=["train", "predict", "evaluate"],
        default="train",
        help="Pipeline mode (default: train)",
    )
    parser.add_argument(
        "--dataset",
        default=None,
        help="Path to CSV dataset. Omit to use synthetic data.",
    )
    parser.add_argument(
        "--model",
        default="models/phishing_detector.pkl",
        help="Path to saved model bundle (for predict/evaluate mode).",
    )
    parser.add_argument(
        "--output-dir",
        default="models",
        help="Directory to save trained model (default: models/).",
    )
    parser.add_argument(
        "--url",
        default=None,
        help="URL to classify (predict mode only).",
    )
    parser.add_argument(
        "--use-network",
        action="store_true",
        help="Enable WHOIS / DNS lookups during feature extraction.",
    )
    parser.add_argument(
        "--fetch-pages",
        action="store_true",
        help="Enable live page fetching for content / page features.",
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=5000,
        help="Number of synthetic samples when no dataset is provided.",
    )
    return parser.parse_args(argv)


# ---------------------------------------------------------------------------
# Pipeline stages
# ---------------------------------------------------------------------------


def run_train(args):
    from utils.data_loader import (
        load_dataset,
        clean_dataset,
        build_feature_matrix,
        split_and_scale,
        generate_synthetic_dataset,
    )
    from models.classifier import (
        train_all,
        evaluate_all,
        best_model,
        feature_importance,
        save_model,
    )

    # 1. Load / generate data
    if args.dataset:
        logger.info("Loading dataset: %s", args.dataset)
        df = load_dataset(args.dataset)
    else:
        logger.info(
            "No dataset provided — using synthetic data (%d samples).", args.samples
        )
        df = generate_synthetic_dataset(n_samples=args.samples)

    # 2. Clean
    df = clean_dataset(df)

    # 3. Feature extraction
    logger.info("Extracting features …")
    feat_df = build_feature_matrix(
        df,
        use_network=args.use_network,
        fetch_pages=args.fetch_pages,
    )

    # 4. Save processed features
    os.makedirs("data/processed", exist_ok=True)
    feat_df.to_csv("data/processed/features.csv", index=False)
    logger.info("Feature matrix saved to data/processed/features.csv")

    # 5. Split and scale
    X_train, X_test, y_train, y_test, feat_names, scaler, vectorizer = split_and_scale(feat_df)

    # 6. Train all models
    logger.info("Training classifiers …")
    fitted = train_all(X_train, y_train)

    # 7. Evaluate
    results = evaluate_all(fitted, X_test, y_test)
    print("\n" + "=" * 60)
    print("MODEL COMPARISON")
    print("=" * 60)
    print(results.to_string(index=False))
    print("=" * 60 + "\n")

    # 8. Save results CSV
    os.makedirs("data/processed", exist_ok=True)
    results.to_csv("data/processed/model_results.csv", index=False)

    # 9. Save best model
    best_name, best_clf = best_model(results, fitted)
    logger.info("Best model: %s (F1=%.4f)", best_name, results.iloc[0]["f1"])

    model_path = save_model(best_clf, scaler, vectorizer, feat_names, output_dir=args.output_dir)
    logger.info("Saved model bundle → %s", model_path)

    # 10. Feature importance
    imp_df = feature_importance(best_clf, feat_names)
    print("\nTOP 10 FEATURES")
    print(imp_df.head(10).to_string(index=False))
    imp_df.to_csv("data/processed/feature_importance.csv", index=False)

    return results, model_path


def run_predict(args):
    from models.classifier import load_model, predict_url

    if not args.url:
        logger.error("--url is required in predict mode.")
        sys.exit(1)

    if not os.path.exists(args.model):
        logger.error("Model not found: %s  — run train mode first.", args.model)
        sys.exit(1)

    clf, scaler, vectorizer, feat_names = load_model(args.model)
    result = predict_url(args.url, clf, scaler, vectorizer, feat_names)

    print("\n" + "=" * 50)
    print(f"URL        : {result['url']}")
    print(f"Prediction : {result['prediction'].upper()}")
    print(f"Confidence : {result['confidence']:.2%}")
    print("=" * 50 + "\n")
    return result


def run_evaluate(args):
    from utils.data_loader import (
        load_dataset,
        clean_dataset,
        build_feature_matrix,
        generate_synthetic_dataset,
    )
    from models.classifier import load_model, evaluate
    import numpy as np

    if not os.path.exists(args.model):
        logger.error("Model not found: %s  — run train mode first.", args.model)
        sys.exit(1)

    clf, scaler, vectorizer, feat_names = load_model(args.model)

    if args.dataset:
        df = load_dataset(args.dataset)
    else:
        logger.info("No dataset provided — evaluating on synthetic data.")
        df = generate_synthetic_dataset(n_samples=1000, random_state=99)

    df = clean_dataset(df)
    feat_df = build_feature_matrix(df, use_network=False, fetch_pages=False)

    drop_cols = {"label", "url", "raw_text"}
    feature_cols = [c for c in feat_df.columns if c not in drop_cols]
    
    X_num = scaler.transform(feat_df[feature_cols].values.astype(float))
    
    if vectorizer and "raw_text" in feat_df.columns:
        X_tfidf = vectorizer.transform(feat_df["raw_text"].fillna("").astype(str).tolist()).toarray()
        X = np.hstack([X_num, X_tfidf])
    else:
        X = X_num
        
    y = feat_df["label"].values.astype(int)

    metrics = evaluate(clf, X, y, name="Saved model")
    print("\nEvaluation results:")
    for key, val in metrics.items():
        if key != "confusion_matrix":
            print(f"  {key}: {val}")
    return metrics


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    args = _parse_args()

    if args.mode == "train":
        run_train(args)
    elif args.mode == "predict":
        run_predict(args)
    elif args.mode == "evaluate":
        run_evaluate(args)
