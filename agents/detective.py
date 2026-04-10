"""
Step 4-5: Labeling & Feature Engineering
FIXED: Stricter Regex (Word Boundaries) + Safer Brute Force Logic
"""
import pandas as pd
import numpy as np
import os
import re
from math import log
from config import OUTPUT_FOLDER

class DetectiveAgent:
    def __init__(self):
        # Strict Regex with \b to prevent false positives
        self.signatures = {
            "sqli": [r"\bunion\s+select\b", r"information_schema", r"' OR '1'='1", r"\bselect\b.*\bfrom\b", r"\binsert\b.*\binto\b"],
            "xss": [r"<script", r"javascript:", r"onerror=", r"alert\(", r"document\.cookie"],
            "path_traversal": [r"\.\./", r"%2e%2e", r"/etc/passwd", r"win\.ini", r"boot\.ini"],
            "command_injection": [r";\s*ls", r"\|\s*nc", r"\$\(.*\)", r"&&\s*whoami", r"\|\s*cat"],
            "ldap_injection": [r"\(\s*\|", r"\)\s*\(", r"&\s*\("]
        }
        self.tool_signatures = ["sqlmap", "nikto", "nmap", "hydra", "curl", "wpscan", "burpsuite", "nessus"]

    def feature_engineering(self, df):
        if df.empty: return df
        # Sort for time calc
        df = df.sort_values(['ip', 'datetime'])
        df['time_diff'] = df.groupby('ip')['datetime'].diff().dt.total_seconds().fillna(0)
        
        # Entropy
        def entropy(s):
            s = str(s)
            if not s: return 0
            prob = [float(s.count(c)) / len(s) for c in set(s)]
            return -sum(p * log(p, 2.0) for p in prob)
        df['entropy'] = df['request'].apply(entropy)
        
        # Is Bot
        bot_pat = '|'.join(re.escape(t) for t in self.tool_signatures)
        df['is_bot'] = df['user_agent'].str.lower().str.contains(bot_pat, regex=True).astype(int)
        
        return df

    def stateless_classification(self, df):
        if df.empty: return df
        if 'label' not in df.columns: df['label'] = ''
        
        ua = df['user_agent'].str.lower().fillna('')
        req = df['request'].str.lower().fillna('')

        # Signature Scan
        for cat, pats in self.signatures.items():
            full_regex = '|'.join(pats)
            mask = ua.str.contains(full_regex, regex=True) | req.str.contains(full_regex, regex=True)
            df.loc[mask, 'label'] += f"{cat},"

        # Tool Scan
        for tool in self.tool_signatures:
            mask = ua.str.contains(tool, regex=False) | req.str.contains(tool, regex=False)
            df.loc[mask, 'label'] += f"{tool},"

        df['label'] = df['label'].str.strip(',').replace('', 'benign')
        return df

    def stateful_detection(self, df):
        if df.empty: return df
        # Optimization: Only check busy IPs
        ip_counts = df['ip'].value_counts()
        suspicious_ips = ip_counts[ip_counts >= 20].index
        if len(suspicious_ips) == 0: return df

        df_sorted = df[df['ip'].isin(suspicious_ips)].sort_values(by=['ip', 'datetime'])
        bf_indices = set()

        for ip, group in df_sorted.groupby('ip'):
            ts = group['datetime'].values.astype(np.int64)
            # 60s Window
            start_idxs = np.searchsorted(ts, ts - 60 * 1e9, side='left')
            counts = np.arange(len(ts)) - start_idxs + 1
            
            if np.any(counts >= 20):
                trigger_points = np.where(counts >= 20)[0]
                for i in trigger_points:
                    bf_indices.update(group.iloc[start_idxs[i]:i + 1].index)

        if bf_indices:
            target_rows = list(bf_indices)
            df.loc[target_rows, 'label'] = df.loc[target_rows, 'label'].apply(
                lambda x: 'brute_force' if x == 'benign' else x + ',brute_force'
            )
        
        df.to_csv(os.path.join(OUTPUT_FOLDER, "debug_3_signatures.csv"), index=False)
        return df