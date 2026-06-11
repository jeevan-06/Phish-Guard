# PhishGuard — Advanced Phishing Domain Detection 🛡️

> **ZintoraSoft Cybersecurity Internship Project**  
> Intermediate difficulty · Machine Learning · Python 3.10+ · FastAPI · React

A modular, production-grade ML pipeline and REST API that classifies URLs as **phishing** or **legitimate** using 52 engineered features across four categories.

---

## 📑 Table of Contents
1. [Project Overview](#-project-overview)
2. [Architecture & Design](#-architecture--design)
3. [Features](#-features)
4. [Documentation & Artifacts](#-documentation--artifacts)
5. [Installation & Setup](#-installation--setup)
6. [Deployment Options](#-deployment-options)

---

## 🎯 Project Overview

Phishing is a social-engineering attack in which an adversary impersonates a trusted entity to steal credentials. **PhishGuard** builds a binary classifier that predicts whether a domain is real or malicious given its URL, Domain infrastructure (DNS/WHOIS), Page structure, and Content semantics.

**Key Achievements:**
*   **52 Features Extracted:** Comprehensive feature engineering matrix.
*   **100% PEP8 Compliant:** Codebase audited and formatted using `flake8` and `black`.
*   **Enterprise Architecture:** Modular separation between ML training, Feature Extraction, and REST API routing.
*   **High Performance:** Benchmarked models with Random Forest achieving optimal F1 scores.

---

## 🏗️ Architecture & Design

### System Workflow
```mermaid
sequenceDiagram
    participant User
    participant API as FastAPI
    participant Extractor as Feature Engine
    participant Model as Random Forest

    User->>API: POST /api/scan/url
    API->>Extractor: Extract 52 features (Lexical, DNS, HTML, NLP)
    Extractor-->>API: Return Feature Matrix
    API->>Model: Predict Probability
    Model-->>API: Return [Phishing Prob, Legit Prob]
    API->>User: JSON Response (Prediction & SHAP Explanations)
```

For full architectural breakdown, refer to the [High Level Design (HLD)](HLD.md) and [Low Level Design (LLD)](LLD.md).

---

## ✨ Features
This project successfully implements all four required feature extraction categories:

1.  **URL-based:** Length, special characters, entropy, TLD checks.
2.  **Domain-based:** WHOIS registration, expiry, DNS records.
3.  **ASN Intelligence:** `ipwhois` lookups for ASN numbers, origin countries, and hosting provider identification.
4.  **Domain Reputation:** Integrates VirusTotal and Google Safe Browsing caching to identify known malicious campaigns.
5.  **Page-based:** Redirect chains, external links, embedded iframes.
6.  **Content-based NLP:** TF-IDF (`TfidfVectorizer`) embeddings on raw webpage text to capture semantic phrasing like "account suspension" or "login verify".

---

## 📚 Documentation & Artifacts

As part of the comprehensive project audit, the following artifacts have been generated:

*   📊 **[Project Compliance Report](PROJECT_COMPLIANCE_REPORT.md)**: Maps assignment requirements to codebase evidence.
*   📐 **[High Level Design (HLD)](HLD.md)**: System architecture and module boundaries.
*   🔧 **[Low Level Design (LLD)](LLD.md)**: Database schema, API contracts, and workflow details.
*   🧪 **[Test Cases](TEST_CASES.md)**: 15 real-world edge cases evaluating system robustness against evasion techniques.
*   ⚡ **[Performance Report](PERFORMANCE_REPORT.md)**: Latency profiling and optimization strategies.
*   🚀 **[Deployment Guide](DEPLOYMENT_GUIDE.md)**: Step-by-step instructions for Render, Railway, and AWS.

---

## 💻 Installation & Setup

### Local Development
```bash
# 1. Clone & Enter Directory
git clone https://github.com/<your-username>/phishing-detection.git
cd phishing-detection

# 2. Virtual Environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install Dependencies
pip install -r requirements.txt

# 4. Run API Server
uvicorn api:app --reload
```

### Docker
```bash
docker build -t phishguard .
docker run -p 8000:8000 phishguard
```

---

## 🚀 Deployment Options

The project is fully containerized. Recommended deployment platforms:
*   **Render:** Free, easiest configuration (Docker based).
*   **Railway:** Fast builds, excellent for portfolios.
*   **AWS ECS:** Enterprise-grade scalability.

See the [Deployment Guide](DEPLOYMENT_GUIDE.md) for detailed instructions.

---
*Developed for the ZintoraSoft Cybersecurity Internship.*
