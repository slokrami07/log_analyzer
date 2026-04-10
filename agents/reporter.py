"""
Automated Reporting - PDF, CSV, JSON export
Chain of custody preservation
"""
import os
import json
from datetime import datetime
from fpdf import FPDF
from config import OUTPUT_FOLDER, DB_FOLDER


class ReportingAgent:
    def generate_reports(self, df, file_hash=None, file_path=None):
        if df.empty or 'label' not in df.columns:
            return

        self._pdf_reports(df)
        self._export_csv(df)
        self._export_json(df)
        if file_hash and file_path:
            self._store_chain_of_custody(df, file_hash, file_path)

    def _pdf_reports(self, df):
        all_tags = set()
        for lbl in df['label'].unique():
            all_tags.update(str(lbl).split(','))
        all_tags.discard('benign')
        all_tags.discard('')

        for tag in all_tags:
            subset = df[df['label'].str.contains(tag, regex=False, na=False)]
            if not subset.empty:
                self._create_pdf(tag, subset)

        benign = df[df['label'] == 'benign']
        if not benign.empty:
            self._create_pdf('Benign_Logs', benign)

    def _create_pdf(self, tag, subset):
        safe_tag = tag.replace('/', '_').replace(' ', '_')
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, f"Forensic Report: {safe_tag.upper()}", ln=True, align='C')
        pdf.set_font("Arial", "", 12)
        pdf.cell(0, 10, f"Incidents: {len(subset)} | Unique IPs: {subset['ip'].nunique()}", ln=True)
        pdf.set_font("Arial", "B", 10)
        pdf.cell(40, 10, "IP", 1)
        pdf.cell(50, 10, "Time", 1)
        pdf.cell(100, 10, "Payload", 1)
        pdf.ln()
        pdf.set_font("Arial", "", 8)
        for _, row in subset.head(100).iterrows():
            pdf.cell(40, 6, str(row.get('ip', ''))[:30], 1)
            pdf.cell(50, 6, str(row.get('datetime', ''))[:40], 1)
            pdf.cell(100, 6, str(row.get('request', ''))[:80].replace('\n', ' '), 1)
            pdf.ln()
        pdf.output(os.path.join(OUTPUT_FOLDER, f"Report_{safe_tag}.pdf"))

    def _export_csv(self, df):
        out_path = os.path.join(OUTPUT_FOLDER, "forensic_report.csv")
        df.to_csv(out_path, index=False)

    def _export_json(self, df):
        sample = df.head(5000).to_dict(orient='records')
        for r in sample:
            for k, v in r.items():
                if hasattr(v, 'isoformat'):
                    r[k] = v.isoformat()
        out_path = os.path.join(OUTPUT_FOLDER, "forensic_report.json")
        with open(out_path, 'w') as f:
            json.dump({"summary": {"total": len(df), "exported": len(sample)}, "logs": sample}, f, indent=2)

    def _store_chain_of_custody(self, df, file_hash, file_path):
        try:
            import sqlite3
            os.makedirs(DB_FOLDER, exist_ok=True)
            db_path = os.path.join(DB_FOLDER, "cyber_forensics_master.db")
            conn = sqlite3.connect(db_path)
            conn.execute(
                "CREATE TABLE IF NOT EXISTS file_registry (file_hash TEXT PRIMARY KEY, filename TEXT, upload_date TEXT)"
            )
            conn.execute("INSERT OR IGNORE INTO file_registry VALUES (?, ?, ?)",
                         (file_hash, os.path.basename(file_path), datetime.now().isoformat()))
            db_df = df.copy()
            for c in db_df.columns:
                if db_df[c].apply(lambda x: isinstance(x, (list, dict))).any():
                    db_df[c] = db_df[c].astype(str)
            db_df['datetime'] = db_df['datetime'].astype(str)
            db_df['source_file_hash'] = file_hash
            db_df.to_sql('master_logs', conn, if_exists='append', index=False)
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"DB storage warning: {e}")
