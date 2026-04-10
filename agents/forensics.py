"""
Step 6 & 9: ML & AI
FIXED: Safe SMOTE (Prevents crashes on small datasets)
"""
import os
import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from imblearn.over_sampling import SMOTE
from config import OUTPUT_FOLDER

class ForensicsAgent:
    def detect_anomalies(self, df):
        features = ['time_diff', 'entropy', 'is_bot']
        # Check if features exist
        if not all(col in df.columns for col in features): return df
        
        X = df[features].fillna(0)
        if len(X) < 20: return df # Too small for IForest

        iso = IsolationForest(contamination=0.01, random_state=42)
        df['anomaly_score'] = iso.fit_predict(X)
        
        # Mark anomalies that are otherwise benign
        mask = (df['anomaly_score'] == -1) & (df['label'] == 'benign')
        df.loc[mask, 'label'] = 'anomaly_detected'
        return df

    def create_binary_flags(self, df):
        df['is_attack'] = (df['label'] != 'benign').astype(int)
        return df

    def train_model(self, df):
        features = ['time_diff', 'entropy', 'is_bot']
        if not all(col in df.columns for col in features): return

        df['is_attack'] = (df['label'] != 'benign').astype(int)
        X = df[features].fillna(0)
        y = df['is_attack']

        # Safety Check: Need 2 classes and enough samples
        if len(y.unique()) < 2 or len(y) < 50:
            print("WARNING: Not enough data for ML Training.")
            return

        try:
            # SMOTE Balancing
            smote = SMOTE(random_state=42, k_neighbors=min(y.value_counts().min()-1, 5))
            X_res, y_res = smote.fit_resample(X, y)
            
            # Train
            model = RandomForestClassifier(n_estimators=100)
            model.fit(X_res, y_res)
            
            # Save
            joblib.dump(model, os.path.join(OUTPUT_FOLDER, "rf_model.pkl"))
            
            # Report
            with open(os.path.join(OUTPUT_FOLDER, "ml_classification_report.txt"), "w") as f:
                f.write("Model Trained Successfully.\nFeatures: " + str(features))
        except Exception as e:
            print(f"ML Training Skipped: {e}")