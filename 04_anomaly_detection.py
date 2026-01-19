"""
PHASE 4: Anomaly Detection
Smart Aadhaar Intelligence System
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import IsolationForest
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

class AnomalyDetector:
    """Detect anomalies using multiple methods"""
    
    def __init__(self):
        self.composite_df = None
        self.anomalies = {}
        
    def load_data(self):
        """Load composite metrics data"""
        print("=" * 80)
        print("PHASE 4: ANOMALY DETECTION")
        print("=" * 80)
        
        self.composite_df = pd.read_csv('outputs/processed_data/composite_metrics.csv', parse_dates=['date'])
        print("\n✓ Loaded composite metrics data")
        return self
    
    def rolling_zscore_detection(self):
        """Detect anomalies using rolling Z-score"""
        print("\n[1/3] Rolling Z-Score Anomaly Detection...")
        
        df = self.composite_df.copy()
        df = df.sort_values('date')
        
        # Calculate rolling statistics
        window = 7
        df['rolling_mean'] = df['total_activity'].rolling(window=window, min_periods=1).mean()
        df['rolling_std'] = df['total_activity'].rolling(window=window, min_periods=1).std()
        
        # Calculate Z-score
        df['z_score'] = np.abs((df['total_activity'] - df['rolling_mean']) / (df['rolling_std'] + 1e-10))
        
        # Flag anomalies (Z-score > 3)
        df['is_anomaly_zscore'] = df['z_score'] > 3
        
        anomaly_count = df['is_anomaly_zscore'].sum()
        anomaly_pct = (anomaly_count / len(df)) * 100
        
        print(f"  ✓ Detected {anomaly_count} anomalies ({anomaly_pct:.2f}%)")
        
        # Visualize
        fig, axes = plt.subplots(2, 1, figsize=(16, 10))
        
        # Time series with anomalies
        axes[0].plot(df['date'], df['total_activity'], label='Total Activity', linewidth=1.5, alpha=0.7)
        axes[0].plot(df['date'], df['rolling_mean'], label='Rolling Mean', linewidth=2, color='green')
        axes[0].scatter(df[df['is_anomaly_zscore']]['date'], 
                       df[df['is_anomaly_zscore']]['total_activity'],
                       color='red', s=100, label='Anomalies', zorder=5, marker='X')
        axes[0].fill_between(df['date'], 
                            df['rolling_mean'] - 3*df['rolling_std'],
                            df['rolling_mean'] + 3*df['rolling_std'],
                            alpha=0.2, color='green', label='±3σ Band')
        axes[0].set_title('Anomaly Detection: Rolling Z-Score Method', fontsize=14, fontweight='bold')
        axes[0].set_ylabel('Total Activity')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Z-score distribution
        axes[1].hist(df['z_score'], bins=50, edgecolor='black', alpha=0.7, color='skyblue')
        axes[1].axvline(x=3, color='red', linestyle='--', linewidth=2, label='Threshold (Z=3)')
        axes[1].set_title('Z-Score Distribution', fontsize=14, fontweight='bold')
        axes[1].set_xlabel('Z-Score')
        axes[1].set_ylabel('Frequency')
        axes[1].legend()
        
        plt.tight_layout()
        plt.savefig('outputs/figures/14_zscore_anomalies.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 14_zscore_anomalies.png")
        
        self.anomalies['zscore'] = df[df['is_anomaly_zscore']][['date', 'state', 'total_activity', 'z_score']]
        return self
    
    def isolation_forest_detection(self):
        """Detect anomalies using Isolation Forest"""
        print("\n[2/3] Isolation Forest Anomaly Detection...")
        
        df = self.composite_df.copy()
        
        # Select features for anomaly detection
        features = ['total_enrolments', 'total_demo_updates', 'total_bio_updates', 
                   'total_activity', 'productivity_index']
        
        X = df[features].fillna(0)
        
        # Train Isolation Forest
        iso_forest = IsolationForest(contamination=0.05, random_state=42, n_estimators=100)
        df['anomaly_score'] = iso_forest.fit_predict(X)
        df['is_anomaly_iforest'] = df['anomaly_score'] == -1
        
        anomaly_count = df['is_anomaly_iforest'].sum()
        anomaly_pct = (anomaly_count / len(df)) * 100
        
        print(f"  ✓ Detected {anomaly_count} anomalies ({anomaly_pct:.2f}%)")
        
        # Visualize
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Scatter plots
        axes[0, 0].scatter(df[~df['is_anomaly_iforest']]['total_enrolments'],
                          df[~df['is_anomaly_iforest']]['total_demo_updates'],
                          alpha=0.5, s=30, label='Normal', color='blue')
        axes[0, 0].scatter(df[df['is_anomaly_iforest']]['total_enrolments'],
                          df[df['is_anomaly_iforest']]['total_demo_updates'],
                          alpha=0.8, s=100, label='Anomaly', color='red', marker='X')
        axes[0, 0].set_xlabel('Total Enrollments')
        axes[0, 0].set_ylabel('Total Demo Updates')
        axes[0, 0].set_title('Enrollments vs Demo Updates', fontweight='bold')
        axes[0, 0].legend()
        
        axes[0, 1].scatter(df[~df['is_anomaly_iforest']]['total_enrolments'],
                          df[~df['is_anomaly_iforest']]['total_bio_updates'],
                          alpha=0.5, s=30, label='Normal', color='blue')
        axes[0, 1].scatter(df[df['is_anomaly_iforest']]['total_enrolments'],
                          df[df['is_anomaly_iforest']]['total_bio_updates'],
                          alpha=0.8, s=100, label='Anomaly', color='red', marker='X')
        axes[0, 1].set_xlabel('Total Enrollments')
        axes[0, 1].set_ylabel('Total Bio Updates')
        axes[0, 1].set_title('Enrollments vs Bio Updates', fontweight='bold')
        axes[0, 1].legend()
        
        axes[1, 0].scatter(df[~df['is_anomaly_iforest']]['total_activity'],
                          df[~df['is_anomaly_iforest']]['productivity_index'],
                          alpha=0.5, s=30, label='Normal', color='blue')
        axes[1, 0].scatter(df[df['is_anomaly_iforest']]['total_activity'],
                          df[df['is_anomaly_iforest']]['productivity_index'],
                          alpha=0.8, s=100, label='Anomaly', color='red', marker='X')
        axes[1, 0].set_xlabel('Total Activity')
        axes[1, 0].set_ylabel('Productivity Index')
        axes[1, 0].set_title('Activity vs Productivity', fontweight='bold')
        axes[1, 0].legend()
        
        # Anomaly timeline
        daily_anomalies = df.groupby('date')['is_anomaly_iforest'].sum()
        axes[1, 1].bar(daily_anomalies.index, daily_anomalies.values, color='red', alpha=0.7)
        axes[1, 1].set_xlabel('Date')
        axes[1, 1].set_ylabel('Number of Anomalies')
        axes[1, 1].set_title('Anomaly Timeline', fontweight='bold')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.suptitle('Isolation Forest Anomaly Detection', fontsize=16, fontweight='bold', y=1.00)
        plt.tight_layout()
        plt.savefig('outputs/figures/15_isolation_forest_anomalies.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 15_isolation_forest_anomalies.png")
        
        self.anomalies['iforest'] = df[df['is_anomaly_iforest']][['date', 'state', 'total_activity', 
                                                                    'total_enrolments', 'total_demo_updates']]
        return self
    
    def changepoint_detection(self):
        """Detect change points in time series"""
        print("\n[3/3] Change Point Detection...")
        
        df = self.composite_df.copy()
        
        # Aggregate by date
        daily_activity = df.groupby('date')['total_activity'].sum().reset_index()
        daily_activity = daily_activity.sort_values('date')
        
        # Calculate cumulative sum
        daily_activity['cumsum'] = daily_activity['total_activity'].cumsum()
        
        # Detect change points using CUSUM
        mean_activity = daily_activity['total_activity'].mean()
        std_activity = daily_activity['total_activity'].std()
        
        daily_activity['cusum'] = (daily_activity['total_activity'] - mean_activity).cumsum()
        daily_activity['cusum_normalized'] = daily_activity['cusum'] / std_activity
        
        # Identify significant changes (threshold = 2 std)
        threshold = 2
        daily_activity['is_changepoint'] = np.abs(daily_activity['cusum_normalized'].diff()) > threshold
        
        changepoint_count = daily_activity['is_changepoint'].sum()
        print(f"  ✓ Detected {changepoint_count} change points")
        
        # Visualize
        fig, axes = plt.subplots(3, 1, figsize=(16, 12))
        
        # Original time series
        axes[0].plot(daily_activity['date'], daily_activity['total_activity'], 
                    linewidth=2, color='#3498db')
        changepoints = daily_activity[daily_activity['is_changepoint']]
        axes[0].scatter(changepoints['date'], changepoints['total_activity'],
                       color='red', s=200, marker='v', label='Change Points', zorder=5)
        axes[0].axhline(y=mean_activity, color='green', linestyle='--', 
                       label=f'Mean: {mean_activity:.0f}')
        axes[0].set_title('Daily Activity with Change Points', fontsize=14, fontweight='bold')
        axes[0].set_ylabel('Total Activity')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Cumulative sum
        axes[1].plot(daily_activity['date'], daily_activity['cumsum'], 
                    linewidth=2, color='#e74c3c')
        axes[1].set_title('Cumulative Sum of Activity', fontsize=14, fontweight='bold')
        axes[1].set_ylabel('Cumulative Activity')
        axes[1].grid(True, alpha=0.3)
        
        # CUSUM
        axes[2].plot(daily_activity['date'], daily_activity['cusum_normalized'], 
                    linewidth=2, color='#2ecc71')
        axes[2].axhline(y=threshold, color='red', linestyle='--', label=f'Threshold: ±{threshold}')
        axes[2].axhline(y=-threshold, color='red', linestyle='--')
        axes[2].axhline(y=0, color='black', linestyle='-', alpha=0.3)
        axes[2].set_title('CUSUM (Normalized)', fontsize=14, fontweight='bold')
        axes[2].set_xlabel('Date')
        axes[2].set_ylabel('Normalized CUSUM')
        axes[2].legend()
        axes[2].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('outputs/figures/16_changepoint_detection.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 16_changepoint_detection.png")
        
        self.anomalies['changepoints'] = changepoints[['date', 'total_activity']]
        return self
    
    def generate_anomaly_report(self):
        """Generate comprehensive anomaly report"""
        print("\n" + "=" * 80)
        print("ANOMALY DETECTION SUMMARY")
        print("=" * 80)
        
        print("\n📊 Anomaly Statistics:")
        print(f"  Z-Score Anomalies: {len(self.anomalies['zscore'])}")
        print(f"  Isolation Forest Anomalies: {len(self.anomalies['iforest'])}")
        print(f"  Change Points: {len(self.anomalies['changepoints'])}")
        
        print("\n🔍 Operational Importance:")
        print("  1. Z-Score Anomalies: Sudden spikes/drops in activity requiring immediate attention")
        print("  2. Isolation Forest: Unusual patterns across multiple metrics indicating systemic issues")
        print("  3. Change Points: Structural shifts in enrollment trends for capacity planning")
        
        # Save anomaly reports
        for name, data in self.anomalies.items():
            if len(data) > 0:
                data.to_csv(f'outputs/processed_data/anomalies_{name}.csv', index=False)
                print(f"\n  ✓ Saved: anomalies_{name}.csv")
        
        # Top anomalous states
        if len(self.anomalies['iforest']) > 0:
            top_anomalous = self.anomalies['iforest']['state'].value_counts().head(10)
            print("\n📍 Top 10 States with Most Anomalies:")
            for state, count in top_anomalous.items():
                print(f"  {state}: {count} anomalies")
        
        print("\n✅ Phase 4 Complete: Anomaly Detection")
        return self

if __name__ == "__main__":
    detector = AnomalyDetector()
    detector.load_data() \
            .rolling_zscore_detection() \
            .isolation_forest_detection() \
            .changepoint_detection() \
            .generate_anomaly_report()
