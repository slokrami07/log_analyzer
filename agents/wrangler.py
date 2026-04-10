import pandas as pd
import os
from config import OUTPUT_FOLDER

class WranglerAgent:
    def process(self, df):
        agg = {}
        if df.empty: return df, agg

        # Ensure we have a way to identify attacks for the charts
        if 'is_attack' not in df.columns:
            if 'label' in df.columns:
                df['is_attack'] = (df['label'] != 'benign').astype(int)
            else:
                df['is_attack'] = 0

        # Create a copy for time-series operations
        df_time = df.copy()
        if 'datetime' in df_time.columns:
            # Ensure datetime is actually datetime objects
            df_time['datetime'] = pd.to_datetime(df_time['datetime'], errors='coerce')
            df_time = df_time.dropna(subset=['datetime'])
            df_time = df_time.set_index('datetime')
            
            # Hourly Summary
            try:
                hourly = df_time.resample('h').agg({
                    'ip': 'count',
                    'is_attack': 'sum'
                }).rename(columns={'ip': 'total_requests', 'is_attack': 'total_attacks'})
                
                hourly = hourly[hourly['total_requests'] > 0]
                agg['hourly_summary'] = hourly
                hourly.to_csv(os.path.join(OUTPUT_FOLDER, "analysis_hourly_summary.csv"))
            except Exception as e:
                print(f"Wrangler Resample Warning: {e}")

        # IP Summary
        if 'ip' in df.columns:
            ip_stats = df.groupby('ip').agg({
                'request': 'count',
                'is_attack': 'sum'
            }).sort_values('is_attack', ascending=False).head(10)
            ip_stats.columns = ['total_requests', 'total_attacks']
            agg['ip_attack_summary'] = ip_stats
            ip_stats.to_csv(os.path.join(OUTPUT_FOLDER, "analysis_ip_summary.csv"))

        return df, agg