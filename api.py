"""
PhishGuard API (v2)
===================
Supports URL, Bulk, and Email scanning, VirusTotal integration,
and analytics via SQLite.
"""

import os
import time
import pandas as pd
from typing import List, Optional
import io
import csv
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from models.classifier import load_model, predict_url
from explainer import explain_prediction
from utils.feature_extractor import get_all_features
from utils.database import (
    log_scan,
    get_recent_threats,
    get_analytics,
    get_reports,
    delete_threat,
    get_scans_by_report,
)
from bulk_scanner import load_urls_from_file
from email_scanner import parse_email, extract_urls_from_email
import virustotal

app = FastAPI(title="PhishGuard Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = "models/phishing_detector.pkl"
clf = None
scaler = None
vectorizer = None
feat_names = None

if os.path.exists(MODEL_PATH):
    try:
        clf, scaler, vectorizer, feat_names = load_model(MODEL_PATH)
    except Exception as e:
        print(f"Failed to load model: {e}")

# Models


class URLRequest(BaseModel):
    url: str
    vt_api_key: Optional[str] = None


# Routes


@app.post("/api/scan/url")
async def scan_url(request: URLRequest):
    if not request.url:
        raise HTTPException(400, "No URL provided")
    if clf is None:
        raise HTTPException(500, "Model not trained.")

    try:
        result = predict_url(request.url, clf, scaler, vectorizer, feat_names)
        tmp_chart_path = "data/processed/api_shap_temp.png"
        os.makedirs("data/processed", exist_ok=True)
        explanation = explain_prediction(
            clf, scaler, vectorizer, feat_names, request.url, output_path=tmp_chart_path
        )

        # VirusTotal
        vt_result = None
        if request.vt_api_key:
            vt_result = virustotal.check_url(request.url, request.vt_api_key)

        # Log to DB
        log_scan(
            request.url,
            "URL Scanner",
            result["prediction"],
            float(result["confidence"]),
        )

        return {
            "url": request.url,
            "prediction": result["prediction"],
            "confidence": float(result["confidence"]),
            "top_features": explanation.get("top_features", []),
            "vt_result": vt_result,
        }
    except Exception as e:
        raise HTTPException(500, f"Analysis failed: {str(e)}")


@app.post("/api/scan/bulk")
async def scan_bulk(file: UploadFile = File(...)):
    if clf is None:
        raise HTTPException(500, "Model not trained.")

    tmp_path = f"data/raw/temp_{file.filename}"
    os.makedirs("data/raw", exist_ok=True)
    with open(tmp_path, "wb") as f:
        f.write(await file.read())

    try:
        urls = load_urls_from_file(tmp_path)
    except Exception as e:
        os.remove(tmp_path)
        raise HTTPException(400, f"Failed to parse file: {str(e)}")

    os.remove(tmp_path)

    results = []
    safe_count = 0
    suspicious_count = 0
    dangerous_count = 0

    for url in urls[:1000]:  # Limit for safety
        try:
            res = predict_url(url, clf, scaler, vectorizer, feat_names, fast_mode=True)
            pred = res["prediction"]
            conf = float(res["confidence"])

            threat_level = "Low"
            if pred == "phishing":
                threat_level = "High" if conf > 0.8 else "Medium"

            if threat_level == "Low":
                safe_count += 1
            elif threat_level == "Medium":
                suspicious_count += 1
            else:
                dangerous_count += 1

            log_scan(url, "Bulk Scanner", pred, conf)

            results.append(
                {
                    "url": url,
                    "status": "Safe" if pred == "legitimate" else "Dangerous",
                    "threatLevel": threat_level,
                    "confidence": conf * 100,
                    "scanTime": time.strftime("%b %d, %Y %I:%M %p"),
                }
            )
        except:
            pass

    return {
        "total": len(urls),
        "safe": safe_count,
        "suspicious": suspicious_count,
        "dangerous": dangerous_count,
        "results": results,
    }


@app.post("/api/scan/email")
async def scan_email(file: UploadFile = File(...)):
    if clf is None:
        raise HTTPException(500, "Model not trained.")

    tmp_path = f"data/raw/temp_{file.filename}"
    os.makedirs("data/raw", exist_ok=True)
    with open(tmp_path, "wb") as f:
        f.write(await file.read())

    try:
        email_data = parse_email(tmp_path)
        urls = extract_urls_from_email(email_data)
    except Exception as e:
        os.remove(tmp_path)
        raise HTTPException(400, f"Failed to parse email: {str(e)}")

    os.remove(tmp_path)

    suspicious_links = []
    max_risk = 0

    for url in urls:
        try:
            res = predict_url(url, clf, scaler, vectorizer, feat_names, fast_mode=True)
            if res["prediction"] == "phishing":
                conf = float(res["confidence"])
                suspicious_links.append(url)
                if conf > max_risk:
                    max_risk = conf
                log_scan(url, "Email Scanner", "phishing", conf)
        except:
            pass

    risk_score = int(max_risk * 100)
    threat_level = (
        "High" if risk_score > 80 else ("Medium" if risk_score > 50 else "Low")
    )

    return {
        "threatDetected": risk_score > 50,
        "riskScore": risk_score,
        "from": email_data["sender"],
        "to": email_data["recipient"],
        "subject": email_data["subject"],
        "date": email_data["date"],
        "threatLevel": threat_level,
        "detectedElements": {
            "suspiciousLinks": len(suspicious_links),
            "links": suspicious_links,
        },
    }


@app.get("/api/stats/models")
async def model_stats():
    # Read the model_results.csv generated during training
    path = "data/processed/model_results.csv"
    if not os.path.exists(path):
        return {"models": []}

    df = pd.read_csv(path)
    models = []
    for _, row in df.iterrows():
        models.append(
            {
                "name": row.get("model", row.get("Model", "Unknown")),
                "accuracy": float(row.get("accuracy", row.get("Accuracy", 0))) * 100,
                "precision": float(row.get("precision", row.get("Precision", 0))) * 100,
                "recall": float(row.get("recall", row.get("Recall", 0))) * 100,
                "f1": float(row.get("f1", row.get("F1", 0))) * 100,
                "status": "Active",
            }
        )
    return {"models": models}


@app.get("/api/stats/analytics")
async def analytics():
    return get_analytics()


@app.get("/api/stats/threats")
async def live_threats():
    return get_recent_threats(limit=50)


@app.delete("/api/threats/{scan_id}")
async def remove_threat(scan_id: int):
    try:
        delete_threat(scan_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(500, f"Delete failed: {str(e)}")


@app.get("/api/reports")
async def reports():
    return get_reports()


@app.get("/api/reports/download")
async def download_report(date: str = None, type: Optional[str] = None):
    if not date:
        date = pd.Timestamp.utcnow().strftime("%Y-%m-%d")
    scans = get_scans_by_report(date, type)

    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(
        [
            "Timestamp",
            "URL",
            "Domain",
            "Scan Type",
            "Prediction",
            "Threat Level",
            "Confidence",
        ]
    )

    for row in scans:
        writer.writerow(
            [
                row["timestamp"],
                row["url"],
                row["domain"],
                row["scan_type"],
                row["prediction"],
                row["threat_level"],
                row["confidence"],
            ]
        )

    response = StreamingResponse(iter([stream.getvalue()]), media_type="text/csv")
    response.headers["Content-Disposition"] = f"attachment; filename=report_{date}.csv"
    return response


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
