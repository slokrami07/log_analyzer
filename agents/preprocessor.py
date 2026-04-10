"""
Step 3: Clean and Preprocess Structured Data
- Convert timestamp to datetime
- Handle missing values
- Normalize URL paths
- Lowercase strings, remove extraneous spaces
"""
import re
import pandas as pd


class PreprocessorAgent:
    def process(self, df):
        if df.empty:
            return df

        df = df.copy()

        df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
        df['request'] = df['request'].fillna('').astype(str).str.strip().str.lower()
        df['user_agent'] = df['user_agent'].fillna('Unknown').astype(str).str.strip()
        df['ip'] = df['ip'].fillna('0.0.0.0').astype(str).str.strip()
        df['status_code'] = pd.to_numeric(df['status_code'], errors='coerce').fillna(0).astype(int)

        df['request'] = df['request'].apply(self._normalize_url)
        df['request'] = df['request'].replace('', 'get /')

        return df

    def _normalize_url(self, s):
        s = str(s).strip().lower()
        s = re.sub(r'\s+', ' ', s)
        if s.endswith('/') and len(s) > 1:
            s = s.rstrip('/')
        if s in ('', 'nan', 'none'):
            return 'get /'
        return s
