"""
Step 1-3: Ingestion, Parsing, and Cleaning
FIXED: Universal JSON Parser (Arrays/Dicts) + Robust Date Regex (Supports 2023!)
"""
import os
import json
import hashlib
import re
import pandas as pd
from datetime import datetime
from config import OUTPUT_FOLDER

class IngestionAgent:
    def __init__(self):
        # Universal Patterns
        self.patterns = {
            # Matches standard web logs
            'standard': re.compile(r'(\d{1,3}(?:\.\d{1,3}){3}).*?\[(.*?)\].*?"(.*?)"\s+(\d{3})'),
            # Matches generic IP
            'ip': re.compile(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'),
            # Matches YYYY-MM-DD (2023, 2024, etc.)
            'date_iso': re.compile(r'(\d{4}-\d{2}-\d{2}.*\d{2}:\d{2}:\d{2})'),
            # Matches DD/Mon/YYYY
            'date_clf': re.compile(r'(\d{2}/\w{3}/\d{4}:\d{2}:\d{2}:\d{2})')
        }

    def calculate_hash(self, file_path):
        """Step 1: Chain of Custody"""
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for b in iter(lambda: f.read(4096), b""):
                sha256.update(b)
        return sha256.hexdigest()

    def identify_log_type(self, file_path):
        return 'auto'

    def parse_logs(self, file_path, log_type='auto'):
        """Step 2: Universal Parsing Logic"""
        data = []
        print(f"DEBUG: Parsing {file_path}...")

        try:
            # STRATEGY A: JSON (Line-by-Line or Full Array)
            try:
                with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                    first_char = f.read(1)
                    f.seek(0)
                    
                    if first_char == '[':
                        # Full File JSON Array
                        try:
                            raw_data = json.load(f)
                            if isinstance(raw_data, list):
                                for entry in raw_data:
                                    parsed = self._normalize_json_entry(entry)
                                    if parsed: data.append(parsed)
                        except:
                            # If file is too big, try line-by-line fallback
                            f.seek(0)
                            pass 

                    elif first_char == '{':
                        # JSON Lines (NDJSON)
                        for line in f:
                            if line.strip():
                                try:
                                    parsed = self._normalize_json_entry(json.loads(line))
                                    if parsed: data.append(parsed)
                                except: pass
            except: pass

            # STRATEGY B: Regex / Text Fallback (If JSON failed or yielded nothing)
            if not data:
                print("DEBUG: JSON parsing yielded no data. Trying Regex...")
                with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                    for line in f:
                        line = line.strip()
                        if not line: continue
                        
                        # Try Standard Web Log Regex
                        m = self.patterns['standard'].search(line)
                        if m:
                            data.append({
                                'ip': m.group(1),
                                'datetime': m.group(2),
                                'request': m.group(3),
                                'status_code': m.group(4),
                                'user_agent': 'Web_Log'
                            })
                            continue
                        
                        # Last Resort: Find any Date and IP
                        # Using search() instead of match() to find it anywhere in the line
                        ip_match = self.patterns['ip'].search(line)
                        date_match = self.patterns['date_iso'].search(line) or self.patterns['date_clf'].search(line)
                        
                        if ip_match and date_match:
                            data.append({
                                'ip': ip_match.group(1),
                                'datetime': date_match.group(1),
                                'request': line, # Store full line as request if we can't parse it
                                'status_code': 200,
                                'user_agent': 'Unknown_Format'
                            })

        except Exception as e:
            print(f"CRITICAL PARSING ERROR: {e}")

        # Step 3: Cleaning & Structuring
        df = pd.DataFrame(data)
        
        # Ensure columns exist
        for col in ['ip', 'datetime', 'request', 'status_code', 'user_agent', 'referrer', 'bytes_sent']:
            if col not in df.columns: df[col] = ''

        # DATE CLEANING
        df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
        df = df.dropna(subset=['datetime']) # Drop invalid dates

        # Final Types
        df['status_code'] = pd.to_numeric(df['status_code'], errors='coerce').fillna(200).astype(int)
        df['request'] = df['request'].fillna('-').astype(str)
        df['ip'] = df['ip'].fillna('0.0.0.0').astype(str)

        os.makedirs(OUTPUT_FOLDER, exist_ok=True)
        df.to_csv(os.path.join(OUTPUT_FOLDER, "structured_logs.csv"), index=False)
        print(f"SUCCESS: Loaded {len(df)} lines.")
        return df

    def _normalize_json_entry(self, entry):
        """Helper: Extracts IP/Date from JSON List OR Dict"""
        ip, dt, req, status, ua = "0.0.0.0", None, str(entry), 200, "Unknown"

        if isinstance(entry, list):
            # Scan list for Date and IP
            for item in entry:
                s = str(item)
                if self.patterns['date_iso'].search(s): dt = s
                elif self.patterns['ip'].match(s) and len(s) > 7 and ip == "0.0.0.0": ip = s
                elif "Mozilla" in s or "Chrome" in s: ua = s

        elif isinstance(entry, dict):
            ip = entry.get('ip', entry.get('source_ip', '0.0.0.0'))
            dt = entry.get('timestamp', entry.get('time', entry.get('date')))
            req = entry.get('request', entry.get('message', str(entry)))
            status = entry.get('status', 200)
            ua = entry.get('user_agent', 'Unknown')

        if dt:
            return {'ip': ip, 'datetime': dt, 'request': req, 'status_code': status, 'user_agent': ua}
        return None