"""
Step 8: Visualization
FIXED: Safe Matplotlib calls
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os
from config import OUTPUT_FOLDER

class VisualizerAgent:
    def generate_all(self, df, agg):
        plt.style.use('seaborn-v0_8-whitegrid')
        
        # 1. Requests per Hour
        if 'hourly_summary' in agg and not agg['hourly_summary'].empty:
            h = agg['hourly_summary']
            plt.figure(figsize=(10, 5))
            plt.plot(h.index, h['total_requests'], label='Total', color='blue')
            plt.plot(h.index, h['total_attacks'], label='Attacks', color='red')
            plt.legend()
            plt.title('Traffic Analysis')
            plt.tight_layout()
            plt.savefig(os.path.join(OUTPUT_FOLDER, "viz_requests_per_hour.png"))
            plt.close()

        # 2. Top IPs
        if 'ip_attack_summary' in agg and not agg['ip_attack_summary'].empty:
            ip_data = agg['ip_attack_summary'].reset_index()
            plt.figure(figsize=(10, 6))
            sns.barplot(x='ip', y='total_attacks', data=ip_data, palette='viridis')
            plt.title('Top Attacking IPs')
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            plt.savefig(os.path.join(OUTPUT_FOLDER, "viz_top_10_attacking_ips.png"))
            plt.close()
            
        # 3. Attack Distribution
        if 'label' in df.columns:
            attacks = df[df['label'] != 'benign']
            if not attacks.empty:
                counts = attacks['label'].value_counts().head(10)
                plt.figure(figsize=(8, 8))
                plt.pie(counts, labels=counts.index, autopct='%1.1f%%', colors=sns.color_palette('pastel'))
                plt.title('Attack Types')
                plt.tight_layout()
                plt.savefig(os.path.join(OUTPUT_FOLDER, "viz_attack_type_distribution.png"))
                plt.close()