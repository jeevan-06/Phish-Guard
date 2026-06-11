"""
VirusTotal Integration
=======================
Cross-checks a URL against 70+ antivirus engines via the free VirusTotal API.
Get your free API key at: https://www.virustotal.com/gui/join-us
"""

import time
import requests

VT_API_BASE = "https://www.virustotal.com/api/v3"


def check_url(url: str, api_key: str) -> dict:
    """
    Submit a URL to VirusTotal and return the analysis result.

    Parameters
    ----------
    url : str
        The URL to check.
    api_key : str
        Your VirusTotal API key.

    Returns
    -------
    dict
        {
          "url": str,
          "malicious": int,       # engines that flagged it
          "suspicious": int,
          "harmless": int,
          "undetected": int,
          "total_engines": int,
          "verdict": str,         # "malicious" / "suspicious" / "clean"
          "permalink": str        # link to full VT report
        }
    """
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        return _mock_result(url)

    headers = {"x-apikey": api_key}

    # Step 1: Submit the URL for scanning
    try:
        submit_resp = requests.post(
            f"{VT_API_BASE}/urls",
            headers=headers,
            data={"url": url},
            timeout=10,
        )
        submit_resp.raise_for_status()
        analysis_id = submit_resp.json()["data"]["id"]
    except Exception as e:
        return {"error": str(e), "url": url, "verdict": "error"}

    # Step 2: Wait briefly then fetch the result
    time.sleep(2)

    try:
        result_resp = requests.get(
            f"{VT_API_BASE}/analyses/{analysis_id}",
            headers=headers,
            timeout=10,
        )
        result_resp.raise_for_status()
        data = result_resp.json()
        stats = data["data"]["attributes"]["stats"]

        malicious = stats.get("malicious", 0)
        suspicious = stats.get("suspicious", 0)
        harmless = stats.get("harmless", 0)
        undetected = stats.get("undetected", 0)
        total = malicious + suspicious + harmless + undetected

        if malicious > 0:
            verdict = "malicious"
        elif suspicious > 0:
            verdict = "suspicious"
        else:
            verdict = "clean"

        return {
            "url": url,
            "malicious": malicious,
            "suspicious": suspicious,
            "harmless": harmless,
            "undetected": undetected,
            "total_engines": total,
            "verdict": verdict,
            "permalink": f"https://www.virustotal.com/gui/url/{analysis_id}",
        }

    except Exception as e:
        return {"error": str(e), "url": url, "verdict": "error"}


def _mock_result(url: str) -> dict:
    """
    Return a mock result when no API key is provided.
    Used for testing and demo purposes.
    """
    url_lower = url.lower()
    suspicious_signals = [
        ".xyz",
        ".tk",
        ".ml",
        "login",
        "verify",
        "secure",
        "paypal",
        "amazon",
        "192.168",
    ]
    score = sum(1 for s in suspicious_signals if s in url_lower)

    if score >= 3:
        verdict, malicious, suspicious = "malicious", 12, 3
    elif score >= 1:
        verdict, malicious, suspicious = "suspicious", 0, 4
    else:
        verdict, malicious, suspicious = "clean", 0, 0

    return {
        "url": url,
        "malicious": malicious,
        "suspicious": suspicious,
        "harmless": 60,
        "undetected": 10,
        "total_engines": 73,
        "verdict": verdict,
        "permalink": "https://www.virustotal.com",
        "note": "Mock result — add your API key for real results",
    }


def format_vt_result(result: dict) -> str:
    """Return a human-readable summary of a VirusTotal result."""
    if "error" in result:
        return f"VirusTotal error: {result['error']}"

    verdict_emoji = {"malicious": "🔴", "suspicious": "🟡", "clean": "🟢"}.get(
        result.get("verdict", ""), "⚪"
    )

    lines = [
        f"{verdict_emoji} VirusTotal: {result.get('verdict', 'unknown').upper()}",
        f"   Malicious engines : {result.get('malicious', 0)}",
        f"   Suspicious engines: {result.get('suspicious', 0)}",
        f"   Harmless engines  : {result.get('harmless', 0)}",
        f"   Total engines     : {result.get('total_engines', 0)}",
        f"   Full report       : {result.get('permalink', '')}",
    ]
    if "note" in result:
        lines.append(f"   ⚠ {result['note']}")

    return "\n".join(lines)
