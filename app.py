import os
import uuid
import threading
import queue
import re
import pandas as pd
import json
from collections import Counter
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# --- IMPORT YOUR NEW AGENT ---
from agents.manager import ManagerAgent
from config import UPLOAD_FOLDER, OUTPUT_FOLDER

app = Flask(__name__)
CORS(app)

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# --- HELPER 1: READ AI RESULTS (From Agents) ---
def extract_dashboard_stats_from_processed(file_path):
    """
    Reads the high-quality labeled data produced by DetectiveAgent & ForensicsAgent.
    """
    try:
        df = pd.read_csv(file_path)
        if df.empty: return None

        stats = {
            "total_logs": len(df),
            "unique_ips": df['ip'].nunique() if 'ip' in df.columns else 0,
            "time_range": "N/A",
            "top_ips": [],
            "attack_dist": {
                "Benign": 0, "SQL Injection": 0, "XSS": 0, "Nmap Scan": 0,
                "Path Traversal": 0, "Brute Force": 0
            },
            "peak_insight": {"time": "None", "volume": 0, "top_ip": "None"}
        }

        # Time Range
        if 'datetime' in df.columns:
            df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
            valid = df['datetime'].dropna()
            if not valid.empty:
                stats["time_range"] = f"{valid.min()} - {valid.max()}"

        # Attack Distribution & Top IPs
        # MAPPING: Agent Labels -> Dashboard Categories
        def map_label(lbl):
            lbl = str(lbl).lower()
            if lbl == 'benign': return 'Benign'
            if 'brute_force' in lbl: return 'Brute Force'
            if 'sqli' in lbl: return 'SQL Injection'
            if 'xss' in lbl: return 'XSS'
            if 'path_traversal' in lbl: return 'Path Traversal'
            if any(x in lbl for x in ['nmap', 'nikto', 'gobuster', 'scan']): return 'Nmap Scan'
            return 'Benign' # Default

        # Count Attacks
        if 'label' in df.columns:
            counts = df['label'].apply(map_label).value_counts()
            for cat, count in counts.items():
                if cat in stats['attack_dist']:
                    stats['attack_dist'][cat] = int(count)

        # Top IPs
        if 'ip' in df.columns:
            top_ips = df['ip'].value_counts().head(5)
            for ip, count in top_ips.items():
                # Get latest info for this IP
                last_row = df[df['ip'] == ip].iloc[-1]
                stats["top_ips"].append({
                    "ip": str(ip),
                    "count": int(count),
                    "last_seen": str(last_row.get('datetime', 'Unknown')),
                    "target": str(last_row.get('request', 'Unknown'))[:50],
                    "type": map_label(last_row.get('label', 'benign'))
                })

        return {"stats": stats}
    except Exception as e:
        print(f"Error reading processed stats: {e}")
        return None

# --- HELPER 2: FAST PARSER (For Immediate Feedback) ---
def quick_stats(file_path):
    """
    Lightweight regex parser for immediate feedback while AI runs.
    """
    try:
        count = 0
        ips = Counter()
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                count += 1
                # Find IP
                m = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', line)
                if m: ips[m.group(1)] += 1
                if count > 5000: break # Limit for speed
        
        return {
            "stats": {
                "total_logs": count,
                "unique_ips": len(ips),
                "top_ips": [{"ip": ip, "count": c} for ip, c in ips.most_common(5)],
                "status": "Analyzing..."
            }
        }
    except:
        return {"stats": {"status": "Error reading file"}}

# --- ROUTES ---

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    f = request.files['file']
    filename = f"{uuid.uuid4().hex}_{f.filename}"
    path = os.path.join(UPLOAD_FOLDER, filename)
    f.save(path)

    print(f"📥 Received file: {filename}")

    # 1. Start the Manager Agent (Background Thread)
    # This runs the full 10-step pipeline: Ingest -> Detect -> Report
    pipeline_queue = queue.Queue()
    threading.Thread(target=lambda: ManagerAgent(pipeline_queue).execute(path)).start()

    # 2. Return Quick Stats (So UI doesn't hang)
    initial_data = quick_stats(path)

    return jsonify({
        "message": "Analysis started in background",
        "filename": filename,
        "dashboard": initial_data
    })

@app.route('/dashboard', methods=['GET'])
def get_dashboard():
    """
    Smart Endpoint: Prefer AI Results, Fallback to Quick Stats
    """
    # 1. Check if Agents have finished (Look for debug_3_signatures.csv)
    ai_output = os.path.join(OUTPUT_FOLDER, "debug_3_signatures.csv")
    
    if os.path.exists(ai_output):
        print("✅ Serving AI-Enhanced Results")
        data = extract_dashboard_stats_from_processed(ai_output)
        if data: return jsonify({"dashboard": data})
    
    # 2. Fallback: Check for partial structure
    struct_log = os.path.join(OUTPUT_FOLDER, "structured_logs.csv")
    if os.path.exists(struct_log):
         data = extract_dashboard_stats_from_processed(struct_log)
         if data: return jsonify({"dashboard": data})

    return jsonify({"error": "Analysis in progress..."})

@app.route('/reports', methods=['GET'])
def list_reports():
    if not os.path.exists(OUTPUT_FOLDER): return jsonify([])
    # List PDFs and CSVs generated by ReporterAgent
    files = sorted([f for f in os.listdir(OUTPUT_FOLDER) if f.endswith('.pdf') or f.endswith('.csv')])
    return jsonify(files)

@app.route('/download/<filename>', methods=['GET'])
def download(filename):
    return send_from_directory(OUTPUT_FOLDER, filename)

if __name__ == '__main__':
    print("🚀 Next-Gen Cyber Forensics Backend Started")
    app.run(debug=True, port=5000)