# AI-Based Log Investigation Framework

An agentic cybersecurity forensics platform that ingests raw server logs, detects attacks, performs anomaly analysis, and presents results in an interactive dashboard with automated forensic reports.

## Problem Statement Alignment

This project is built for the ISEA hackathon theme:

- Cluster: **Cyber Forensics**
- Title: **Artificial Intelligence based Log Investigation Framework for Next-Generation Cyber Forensics**

It addresses:

- Large-scale log ingestion and parsing
- Attack detection and anomaly inference
- Correlation and aggregation for investigations
- Exportable forensic artifacts for incident response

## Core Features

- **Web Dashboard (React + Tailwind)** for upload, live progress, attack insights, and deep log inspection
- **Log Ingestion & Parsing** for:
  - Apache/Nginx access logs
  - JSON dictionary logs
  - JSON array logs (custom server format)
- **Attack Detection Engine**:
  - Signature-based detection (SQLi, XSS, path traversal, command injection, LDAP injection, info leakage)
  - Tool fingerprinting (nmap, nikto, sqlmap, hydra, wpscan, etc.)
  - Stateful brute-force detection (sliding 60-second window)
- **AI Layer**:
  - Isolation Forest anomaly detection
  - Random Forest classifier for benign vs attack
  - XAI artifacts (feature importance, confusion matrix)
- **Data Wrangling & EDA**:
  - Top attacker IPs
  - Hourly/daily aggregations
  - Attack distributions and timelines
- **Automated Reporting**:
  - PDF reports per attack label
  - CSV/JSON exports
- **Chain of Custody**:
  - SHA-256 hash of uploaded file
  - SQLite archival for auditability

## Project Structure

```text
cyber_forensic_agentic/
├── app.py                       # Flask API (upload/dashboard/reports/download)
├── config.py                    # Folder configs
├── agents/
│   ├── manager.py               # End-to-end pipeline orchestrator
│   ├── ingestion.py             # Parse raw logs to structured data
│   ├── preprocessor.py          # Cleaning + normalization
│   ├── detective.py             # Labeling + feature engineering + brute force logic
│   ├── forensics.py             # Anomaly detection + ML + balancing
│   ├── wrangler.py              # Aggregation and summaries
│   ├── visualizer.py            # EDA charts
│   └── reporter.py              # PDF/CSV/JSON and DB archival
├── client/                      # React + Vite + Tailwind frontend
├── uploads/                     # Uploaded log files
├── classified_output/           # Output CSV/PDF/visual artifacts
└── central_db/                  # SQLite database storage
```

## Pipeline (10 Steps)

1. **Load and inspect raw logs**
2. **Parse into structured dataset**
3. **Clean and preprocess data**
4. **Label benign/attack categories**
5. **Engineer ML-relevant security features**
6. **Balance dataset (SMOTE)**
7. **Wrangle/aggregate for investigations**
8. **Visualize traffic and attacks**
9. **Train/evaluate basic classifier**
10. **Export reusable artifacts and reports**

## Detection Categories

- `sqli`
- `xss`
- `path_traversal`
- `command_injection`
- `ldap_injection`
- `info_leakage`
- `brute_force`
- scanner/tool signatures (e.g., `nmap`, `nikto`, `sqlmap`, `hydra`, `wpscan`, `zgrab`, `gobuster`, `dirb`, `nessus`, etc.)
- `anomaly_detected`

## Tech Stack

- **Backend**: Python, Flask, Pandas, NumPy, Scikit-learn, imbalanced-learn, Matplotlib, Seaborn, FPDF
- **Frontend**: React, Vite, Tailwind CSS, Recharts, Axios
- **Storage**: SQLite

## Setup & Run

### 1) Backend

```bash
pip install -r requirements.txt
python app.py
```

Backend runs at: `http://127.0.0.1:5000`

### 2) Frontend

```bash
cd client
npm install
npm run dev
```

Frontend runs at: `http://127.0.0.1:5173` (default Vite port)

## API Endpoints

- `POST /upload` - upload a log and start analysis
- `GET /dashboard` - fetch latest dashboard-ready stats/logs
- `GET /reports` - list generated reports and exports
- `GET /download/<filename>` - download report/export files

## Output Artifacts

Generated under `classified_output/`:

- `structured_logs.csv`
- `debug_1_parsed.csv`
- `debug_2_features.csv`
- `debug_3_signatures.csv`
- `forensic_report.csv`
- `forensic_report.json`
- `Report_<label>.pdf`
- `viz_*.png` charts
- `ml_classification_report.txt`
- `viz_feature_importance.png`
- `viz_confusion_matrix.png`

## Notes

- This is a forensic-assist platform, not a final legal decision engine.
- Detection quality depends on log completeness and pattern coverage.
- For production, add:
  - authentication and role-based access
  - stronger false-positive reduction rules
  - SIEM/SOAR integrations
  - deployment hardening and observability
