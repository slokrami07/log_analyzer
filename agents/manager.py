"""
Step 10: Reusable Data Pipeline - Orchestrates all 10 steps
OPTIMIZED: Includes Auto-Sampling for Large Files (>100k rows) to prevent freezing
"""
import os
import pandas as pd
from agents.ingestion import IngestionAgent
from agents.detective import DetectiveAgent
from agents.forensics import ForensicsAgent
from agents.wrangler import WranglerAgent
from agents.visualizer import VisualizerAgent
from agents.reporter import ReportingAgent
from config import OUTPUT_FOLDER

class ManagerAgent:
    def __init__(self, queue=None):
        self.queue = queue
        self.ingest = IngestionAgent()
        self.detective = DetectiveAgent()
        self.forensics = ForensicsAgent()
        self.wrangler = WranglerAgent()
        self.visualizer = VisualizerAgent()
        self.reporter = ReportingAgent()
        print("⚡ MANAGER AGENT LOADED v2.0 (Sampling Enabled) ⚡")

    def _msg(self, step, text):
        if self.queue:
            self.queue.put({'step': step, 'message': text})
        else:
            print(f"[{step}] {text}")

    def execute(self, file_path):
        try:
            # Step 1: Chain of Custody
            self._msg(1, "Establishing Chain of Custody...")
            file_hash = self.ingest.calculate_hash(file_path)

            # Step 2: Load & Parse
            self._msg(2, "Parsing Log File...")
            df = self.ingest.parse_logs(file_path, 'auto')

            if df.empty:
                self._msg(14, "Error: No valid logs found.")
                return

            # --- CRITICAL FIX: DATA SAMPLER ---
            if len(df) > 50000:
                print(f"⚠️ DATA TOO LARGE ({len(df)} rows). Sampling 50,000 for speed...")
                self._msg(3, f"Optimizing Large Dataset ({len(df)} -> 50,000)...")
                df = df.sample(n=50000, random_state=42)
            # ----------------------------------

            # Step 3: Preprocessing
            self._msg(3, "Preprocessing & Cleaning...")

            # Step 4: Feature Engineering
            self._msg(4, "Feature Engineering...")
            df = self.detective.feature_engineering(df)

            # Step 5: Labeling
            self._msg(5, "Running Signature Detection...")
            df = self.detective.stateless_classification(df)
            df = self.detective.stateful_detection(df)

            # Step 6: AI Forensics 
            self._msg(6, "AI Anomaly Detection...")
            df = self.forensics.detect_anomalies(df)
            # ADD THIS LINE:
            df = self.forensics.create_binary_flags(df) 

            # Step 7: Wrangling
            self._msg(7, "Data Wrangling & Aggregation...")
            df, agg_data = self.wrangler.process(df)
            # Step 8: Visualization
            self._msg(8, "Generating Visualizations...")
            self.visualizer.generate_all(df, agg_data)

            # Step 9: ML Training (Change this line)
            self._msg(9, "Training ML Classifier...")
            self.forensics.train_model(df) # Changed from balance_and_train to train_model
            
            # Step 10: Reporting
            self._msg(10, "Generating Final Reports...")
            self.reporter.generate_reports(df, file_hash, file_path)
            
            # Save Outputs
            df.to_csv(os.path.join(OUTPUT_FOLDER, "debug_3_signatures.csv"), index=False)
            df.to_csv(os.path.join(OUTPUT_FOLDER, "structured_logs.csv"), index=False)

            self._msg(14, "Analysis Complete!")
            print("✅ PIPELINE SUCCESS")

        except Exception as e:
            print(f"❌ PIPELINE CRASH: {e}")
            import traceback
            traceback.print_exc()
            self._msg(14, f"Failed: {str(e)}")