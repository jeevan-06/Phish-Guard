"""
Bulk URL Scanner
=================
Scan hundreds of URLs from a .txt or .csv file in one go.
Results are saved as a CSV with predictions, confidence scores,
and all extracted features.

Usage
-----
python bulk_scanner.py --input urls.txt --output results.csv
python bulk_scanner.py --input urls.csv --url-column url
"""

import argparse
import logging
import os
import sys
import time

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

MODEL_PATH = "models/phishing_detector.pkl"


def load_urls_from_file(filepath: str, url_column: str = None) -> list:
    """
    Load URLs from a .txt file (one per line) or a .csv file.

    Parameters
    ----------
    filepath : str
    url_column : str  column name in CSV (auto-detected if None)

    Returns
    -------
    list of str
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".txt":
        with open(filepath, "r", encoding="utf-8") as f:
            urls = [line.strip() for line in f if line.strip()]
        logger.info("Loaded %d URLs from %s", len(urls), filepath)
        return urls

    elif ext == ".csv":
        df = pd.read_csv(filepath)
        df.columns = [c.strip().lower() for c in df.columns]

        if url_column:
            col = url_column.lower()
        else:
            candidates = ["url", "domain", "link", "address"]
            col = next((c for c in candidates if c in df.columns), df.columns[0])

        urls = df[col].dropna().astype(str).tolist()
        logger.info("Loaded %d URLs from column '%s' in %s", len(urls), col, filepath)
        return urls

    else:
        raise ValueError(f"Unsupported file type: {ext}  (use .txt or .csv)")


def scan_bulk(
    urls: list,
    model_path: str = MODEL_PATH,
    use_virustotal: bool = False,
    vt_api_key: str = None,
    delay: float = 0.0,
) -> pd.DataFrame:
    """
    Run phishing detection on a list of URLs.

    Parameters
    ----------
    urls : list of str
    model_path : str
    use_virustotal : bool
    vt_api_key : str
    delay : float  seconds to wait between requests (for VT rate limiting)

    Returns
    -------
    pd.DataFrame  with columns: url, prediction, confidence, [vt_verdict, ...]
    """
    from models.classifier import load_model, predict_url

    if not os.path.exists(model_path):
        logger.error(
            "Model not found: %s — run: python main.py --mode train", model_path
        )
        sys.exit(1)

    clf, scaler, feature_names = load_model(model_path)
    records = []
    total = len(urls)

    for i, url in enumerate(urls, 1):
        logger.info("[%d/%d] Scanning: %s", i, total, url[:60])

        result = predict_url(url, clf, scaler, feature_names)
        record = {
            "url": url,
            "prediction": result["prediction"],
            "confidence": result["confidence"],
        }

        if use_virustotal and vt_api_key:
            from virustotal import check_url

            vt = check_url(url, vt_api_key)
            record["vt_verdict"] = vt.get("verdict", "error")
            record["vt_malicious"] = vt.get("malicious", 0)
            record["vt_suspicious"] = vt.get("suspicious", 0)
            record["vt_total"] = vt.get("total_engines", 0)
            record["vt_link"] = vt.get("permalink", "")
            if delay:
                time.sleep(delay)

        records.append(record)

    df = pd.DataFrame(records)
    return df


def save_results(df: pd.DataFrame, output_path: str):
    """Save scan results to CSV."""
    os.makedirs(
        os.path.dirname(output_path) if os.path.dirname(output_path) else ".",
        exist_ok=True,
    )
    df.to_csv(output_path, index=False)

    phishing_count = (df["prediction"] == "phishing").sum()
    legit_count = (df["prediction"] == "legitimate").sum()

    print("\n" + "=" * 55)
    print(f"  BULK SCAN COMPLETE")
    print("=" * 55)
    print(f"  Total URLs scanned : {len(df)}")
    print(
        f"  Phishing detected  : {phishing_count} ({100*phishing_count/len(df):.1f}%)"
    )
    print(f"  Legitimate         : {legit_count} ({100*legit_count/len(df):.1f}%)")
    print(f"  Results saved to   : {output_path}")
    print("=" * 55 + "\n")

    print("TOP THREATS (highest confidence phishing):")
    threats = df[df["prediction"] == "phishing"].nlargest(5, "confidence")
    if len(threats):
        print(threats[["url", "confidence"]].to_string(index=False))
    else:
        print("  None found.")
    print()


def _parse_args():
    parser = argparse.ArgumentParser(description="Bulk URL Phishing Scanner")
    parser.add_argument(
        "--input", required=True, help="Path to .txt or .csv file of URLs"
    )
    parser.add_argument(
        "--output", default="data/processed/bulk_results.csv", help="Output CSV path"
    )
    parser.add_argument(
        "--url-column", default=None, help="CSV column name containing URLs"
    )
    parser.add_argument(
        "--virustotal", action="store_true", help="Enable VirusTotal cross-check"
    )
    parser.add_argument("--vt-key", default=None, help="VirusTotal API key")
    parser.add_argument(
        "--delay", type=float, default=1.0, help="Delay between VT requests (seconds)"
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    urls = load_urls_from_file(args.input, args.url_column)
    df = scan_bulk(
        urls,
        use_virustotal=args.virustotal,
        vt_api_key=args.vt_key,
        delay=args.delay,
    )
    save_results(df, args.output)
