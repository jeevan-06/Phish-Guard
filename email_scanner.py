"""
Email Phishing Scanner
=======================
Parses a raw .eml email file, extracts all URLs from the body,
and runs phishing detection on each one.

Usage
-----
python email_scanner.py --email suspicious_email.eml
python email_scanner.py --email email.eml --virustotal --vt-key YOUR_KEY
"""

import argparse
import email
import logging
import os
import re
import sys
from email import policy
from email.parser import BytesParser

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# Regex to extract URLs from plain text / HTML
URL_PATTERN = re.compile(
    r"https?://[^\s\"'<>\]\)]+",
    re.IGNORECASE,
)


def parse_email(filepath: str) -> dict:
    """
    Parse a .eml file and extract metadata + body text.

    Returns
    -------
    dict with keys: subject, sender, recipient, date, body_text, body_html
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Email file not found: {filepath}")

    with open(filepath, "rb") as f:
        msg = BytesParser(policy=policy.default).parse(f)

    body_text = ""
    body_html = ""

    if msg.is_multipart():
        for part in msg.walk():
            ct = part.get_content_type()
            try:
                payload = part.get_payload(decode=True)
                if payload is None:
                    continue
                decoded = payload.decode(
                    part.get_content_charset() or "utf-8", errors="replace"
                )
                if ct == "text/plain":
                    body_text += decoded
                elif ct == "text/html":
                    body_html += decoded
            except Exception:
                pass
    else:
        try:
            payload = msg.get_payload(decode=True)
            if payload:
                decoded = payload.decode(
                    msg.get_content_charset() or "utf-8", errors="replace"
                )
                if msg.get_content_type() == "text/html":
                    body_html = decoded
                else:
                    body_text = decoded
        except Exception:
            pass

    return {
        "subject": str(msg.get("subject", "(no subject)")),
        "sender": str(msg.get("from", "(unknown)")),
        "recipient": str(msg.get("to", "(unknown)")),
        "date": str(msg.get("date", "(unknown)")),
        "body_text": body_text,
        "body_html": body_html,
    }


def extract_urls_from_email(email_data: dict) -> list:
    """
    Extract all unique URLs found in the email body (text + HTML).

    Returns
    -------
    list of str
    """
    combined = email_data["body_text"] + " " + email_data["body_html"]
    urls = list(set(URL_PATTERN.findall(combined)))

    # Clean trailing punctuation
    urls = [u.rstrip(".,;:!?)\"'") for u in urls]
    urls = [u for u in urls if len(u) > 10]

    logger.info("Found %d unique URLs in email.", len(urls))
    return urls


def scan_email(
    filepath: str,
    use_virustotal: bool = False,
    vt_api_key: str = None,
) -> dict:
    """
    Full email phishing scan pipeline.

    Parameters
    ----------
    filepath : str  path to .eml file
    use_virustotal : bool
    vt_api_key : str

    Returns
    -------
    dict with email metadata + URL scan results
    """
    from models.classifier import load_model, predict_url

    logger.info("Parsing email: %s", filepath)
    email_data = parse_email(filepath)

    print("\n" + "=" * 55)
    print("  EMAIL METADATA")
    print("=" * 55)
    print(f"  Subject  : {email_data['subject']}")
    print(f"  From     : {email_data['sender']}")
    print(f"  To       : {email_data['recipient']}")
    print(f"  Date     : {email_data['date']}")
    print("=" * 55)

    urls = extract_urls_from_email(email_data)

    if not urls:
        print("\n  No URLs found in this email.\n")
        return {**email_data, "urls": [], "scan_results": pd.DataFrame()}

    # Load model
    model_path = "models/phishing_detector.pkl"
    if not os.path.exists(model_path):
        logger.error("Model not found — run: python main.py --mode train")
        sys.exit(1)

    clf, scaler, feature_names = load_model(model_path)
    records = []

    print(f"\n  Scanning {len(urls)} URLs found in email...\n")

    for url in urls:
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

        records.append(record)
        tag = "[X] PHISHING" if result["prediction"] == "phishing" else "[OK] LEGIT   "
        print(f"  {tag}  {result['confidence']:.0%}  {url[:55]}")

    df = pd.DataFrame(records)
    phishing_count = (df["prediction"] == "phishing").sum()

    print("\n" + "=" * 55)
    if phishing_count > 0:
        print(f"  [!] WARNING: {phishing_count} PHISHING URL(s) found in this email!")
    else:
        print("  [OK] No phishing URLs detected in this email.")
    print("=" * 55 + "\n")

    # Save results
    out_path = "data/processed/email_scan_results.csv"
    os.makedirs("data/processed", exist_ok=True)
    df.to_csv(out_path, index=False)
    logger.info("Results saved to %s", out_path)

    return {**email_data, "urls": urls, "scan_results": df}


def create_sample_phishing_email(output_path: str = "sample_phishing.eml"):
    """Create a sample phishing .eml file for testing."""
    content = """From: security-alert@paypa1-secure.com
To: victim@example.com
Subject: URGENT: Your PayPal account has been suspended
Date: Wed, 04 Jun 2025 10:00:00 +0000
MIME-Version: 1.0
Content-Type: text/html; charset=UTF-8

<html>
<body>
<p>Dear Customer,</p>
<p>Your account has been suspended. Click below to verify immediately:</p>
<a href="http://paypal-secure-verify.xyz/login?token=abc123">Verify Now</a>
<p>Also check: http://amaz0n-account-update.tk/confirm</p>
<p>Or visit: https://192.168.1.1/secure/banking</p>
<p>Regards, Security Team</p>
</body>
</html>
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Sample phishing email created: {output_path}")
    return output_path


def _parse_args():
    parser = argparse.ArgumentParser(description="Email Phishing Scanner")
    parser.add_argument("--email", help="Path to .eml email file")
    parser.add_argument(
        "--create-sample",
        action="store_true",
        help="Create a sample phishing email for testing",
    )
    parser.add_argument("--virustotal", action="store_true")
    parser.add_argument("--vt-key", default=None)
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()

    if args.create_sample:
        path = create_sample_phishing_email()
        print(f"Now run: python email_scanner.py --email {path}")
        sys.exit(0)

    if not args.email:
        print("Usage: python email_scanner.py --email your_email.eml")
        print("       python email_scanner.py --create-sample")
        sys.exit(1)

    scan_email(args.email, args.virustotal, args.vt_key)
