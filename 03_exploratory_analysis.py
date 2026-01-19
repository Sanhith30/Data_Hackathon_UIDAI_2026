"""
PHASE 3: Exploratory Data Analysis (EDA)
Smart Aadhaar Intelligence System
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
import os
warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

class ExploratoryAnalyzer:
    """Comprehensive EDA with univariate, bivariate, and trivariate analysis"""
    
    def __init__(self):
        self.enrolment_df = None
        self.demographic_df = None
        self.biometric_df = None
        self.composite_df = None
        os.makedirs('outputs/figures', exist_ok=True)
        
    def load_data(self):
        """Load feature-engineered datasets"""
        print("=" * 80)
        print("PHASE 3: EXPLORATORY DATA ANALYSIS")
        print("=" * 80)
        
        self.enrolment_df = pd.read_csv('outputs/processed_data/enrolment_featured.csv', parse_dates=['date'])
        self.demographic_df = pd.read_csv('outputs/processed_data/demographic_featured.csv', parse_dates=['date'])
        self.biometric_df = pd.read_csv('outputs/processed_data/biometric_featured.csv', parse_dates=['date'])
        self.composite_df = pd.read_csv('outputs/processed_data/composite_metrics.csv', parse_dates=['date'])
        
        print("\n✓ Loaded feature-engineered datasets")
        return self
    
    def univariate_analysis(self):
        """Univariate analysis with distributions and rankings"""
        print("\n" + "=" * 80)
        print("UNIVARIATE ANALYSIS")
        print("=" * 80)
        
        # 1. Distribution of Total Enrollments
        print("\n[1/6] Enrollment Distribution Analysis...")
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Histogram
        axes[0, 0].hist(self.enrolment_df['total_enrolments'], bins=50, edgecolor='black', alpha=0.7)
        axes[0, 0].set_title('Distribution of Total Enrollments', fontsize=14, fontweight='bold')
        axes[0, 0].set_xlabel('Total Enrollments')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].axvline(self.enrolment_df['total_enrolments'].mean(), color='red', 
                           linestyle='--', label=f'Mean: {self.enrolment_df["total_enrolments"].mean():.0f}')
        axes[0, 0].legend()
        
        # Box plot
        axes[0, 1].boxplot(self.enrolment_df['total_enrolments'], vert=True)
        axes[0, 1].set_title('Enrollment Outlier Detection', fontsize=14, fontweight='bold')
        axes[0, 1].set_ylabel('Total Enrollments')
        
        # Age group distribution
        age_groups = ['age_0_5', 'age_5_17', 'age_18_greater']
        age_totals = [self.enrolment_df[col].sum() for col in age_groups]
        axes[1, 0].bar(['0-5 years', '5-17 years', '18+ years'], age_totals, color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
        axes[1, 0].set_title('Total Enrollments by Age Group', fontsize=14, fontweight='bold')
        axes[1, 0].set_ylabel('Total Enrollments')
        for i, v in enumerate(age_totals):
            axes[1, 0].text(i, v, f'{v:,.0f}', ha='center', va='bottom')
        
        # Temporal trend
        daily_enrol = self.enrolment_df.groupby('date')['total_enrolments'].sum()
        axes[1, 1].plot(daily_enrol.index, daily_enrol.values, linewidth=2, color='#2E86AB')
        axes[1, 1].set_title('Daily Enrollment Trend', fontsize=14, fontweight='bold')
        axes[1, 1].set_xlabel('Date')
        axes[1, 1].set_ylabel('Total Enrollments')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig('outputs/figures/01_univariate_enrollments.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 01_univariate_enrollments.png")
        
        # 2. State-wise Rankings
        print("\n[2/6] State-wise Ranking Analysis...")
        state_enrol = self.enrolment_df.groupby('state')['total_enrolments'].sum().sort_values(ascending=False)
        
        fig, ax = plt.subplots(figsize=(14, 10))
        top_20_states = state_enrol.head(20)
        bars = ax.barh(range(len(top_20_states)), top_20_states.values, color=plt.cm.viridis(np.linspace(0, 1, 20)))
        ax.set_yticks(range(len(top_20_states)))
        ax.set_yticklabels(top_20_states.index)
        ax.set_xlabel('Total Enrollments', fontsize=12)
        ax.set_title('Top 20 States by Total Enrollments', fontsize=16, fontweight='bold')
        ax.invert_yaxis()
        
        for i, (idx, val) in enumerate(top_20_states.items()):
            ax.text(val, i, f' {val:,.0f}', va='center', fontsize=9)
        
        plt.tight_layout()
        plt.savefig('outputs/figures/02_state_rankings.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 02_state_rankings.png")
        
        # 3. Update Distribution Analysis
        print("\n[3/6] Update Distribution Analysis...")
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # Demographic updates
        axes[0].hist(self.demographic_df['total_demo_updates'], bins=50, edgecolor='black', alpha=0.7, color='#FF6B6B')
        axes[0].set_title('Distribution of Demographic Updates', fontsize=14, fontweight='bold')
        axes[0].set_xlabel('Total Updates')
        axes[0].set_ylabel('Frequency')
        axes[0].axvline(self.demographic_df['total_demo_updates'].mean(), color='darkred', 
                       linestyle='--', label=f'Mean: {self.demographic_df["total_demo_updates"].mean():.0f}')
        axes[0].legend()
        
        # Biometric updates
        axes[1].hist(self.biometric_df['total_bio_updates'], bins=50, edgecolor='black', alpha=0.7, color='#4ECDC4')
        axes[1].set_title('Distribution of Biometric Updates', fontsize=14, fontweight='bold')
        axes[1].set_xlabel('Total Updates')
        axes[1].set_ylabel('Frequency')
        axes[1].axvline(self.biometric_df['total_bio_updates'].mean(), color='darkblue', 
                       linestyle='--', label=f'Mean: {self.biometric_df["total_bio_updates"].mean():.0f}')
        axes[1].legend()
        
        plt.tight_layout()
        plt.savefig('outputs/figures/03_update_distributions.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 03_update_distributions.png")
        
        # 4. Temporal Decomposition
        print("\n[4/6] Temporal Trend Decomposition...")
        fig, axes = plt.subplots(3, 1, figsize=(16, 12))
        
        # Monthly trend
        monthly_enrol = self.enrolment_df.groupby(self.enrolment_df['date'].dt.to_period('M'))['total_enrolments'].sum()
        axes[0].plot(monthly_enrol.index.astype(str), monthly_enrol.values, marker='o', linewidth=2, markersize=8)
        axes[0].set_title('Monthly Enrollment Trend', fontsize=14, fontweight='bold')
        axes[0].set_ylabel('Total Enrollments')
        axes[0].tick_params(axis='x', rotation=45)
        axes[0].grid(True, alpha=0.3)
        
        # Weekly pattern
        weekly_pattern = self.enrolment_df.groupby('day_of_week')['total_enrolments'].mean()
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        axes[1].bar(days, weekly_pattern.values, color='#45B7D1', edgecolor='black')
        axes[1].set_title('Average Enrollments by Day of Week', fontsize=14, fontweight='bold')
        axes[1].set_ylabel('Average Enrollments')
        
        # Quarterly pattern
        quarterly = self.enrolment_df.groupby('quarter')['total_enrolments'].sum()
        axes[2].bar(['Q1', 'Q2', 'Q3', 'Q4'], quarterly.values, color='#F38181', edgecolor='black')
        axes[2].set_title('Total Enrollments by Quarter', fontsize=14, fontweight='bold')
        axes[2].set_ylabel('Total Enrollments')
        for i, v in enumerate(quarterly.values):
            axes[2].text(i, v, f'{v:,.0f}', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig('outputs/figures/04_temporal_decomposition.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 04_temporal_decomposition.png")
        
        # 5. Statistical Summary
        print("\n[5/6] Statistical Summary...")
        summary_stats = pd.DataFrame({
            'Metric': ['Total Enrollments', 'Demographic Updates', 'Biometric Updates'],
            'Count': [
                len(self.enrolment_df),
                len(self.demographic_df),
                len(self.biometric_df)
            ],
            'Sum': [
                self.enrolment_df['total_enrolments'].sum(),
                self.demographic_df['total_demo_updates'].sum(),
                self.biometric_df['total_bio_updates'].sum()
            ],
            'Mean': [
                self.enrolment_df['total_enrolments'].mean(),
                self.demographic_df['total_demo_updates'].mean(),
                self.biometric_df['total_bio_updates'].mean()
            ],
            'Std': [
                self.enrolment_df['total_enrolments'].std(),
                self.demographic_df['total_demo_updates'].std(),
                self.biometric_df['total_bio_updates'].std()
            ],
            'Min': [
                self.enrolment_df['total_enrolments'].min(),
                self.demographic_df['total_demo_updates'].min(),
                self.biometric_df['total_bio_updates'].min()
            ],
            'Max': [
                self.enrolment_df['total_enrolments'].max(),
                self.demographic_df['total_demo_updates'].max(),
                self.biometric_df['total_bio_updates'].max()
            ]
        })
        
        print("\n" + summary_stats.to_string(index=False))
        summary_stats.to_csv('outputs/processed_data/statistical_summary.csv', index=False)
        
        # 6. District-level Analysis
        print("\n[6/6] District-level Analysis...")
        district_enrol = self.enrolment_df.groupby('district')['total_enrolments'].sum().sort_values(ascending=False).head(30)
        
        fig, ax = plt.subplots(figsize=(14, 10))
        bars = ax.barh(range(len(district_enrol)), district_enrol.values, color=plt.cm.plasma(np.linspace(0, 1, 30)))
        ax.set_yticks(range(len(district_enrol)))
        ax.set_yticklabels(district_enrol.index, fontsize=9)
        ax.set_xlabel('Total Enrollments', fontsize=12)
        ax.set_title('Top 30 Districts by Total Enrollments', fontsize=16, fontweight='bold')
        ax.invert_yaxis()
        
        plt.tight_layout()
        plt.savefig('outputs/figures/05_district_rankings.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 05_district_rankings.png")
        
        print("\n✅ Univariate Analysis Complete")
        return self

    def bivariate_analysis(self):
        """Bivariate analysis - relationships between variables"""
        print("\n" + "=" * 80)
        print("BIVARIATE ANALYSIS")
        print("=" * 80)
        
        # 1. Correlation Analysis
        print("\n[1/5] Correlation Heatmap...")
        
        # Select numeric columns for correlation
        numeric_cols = ['total_enrolments', 'age_0_5', 'age_5_17', 'age_18_greater', 
                       'enrolment_growth_rate', 'seasonal_index', 'center_load_index']
        corr_data = self.enrolment_df[numeric_cols].corr()
        
        fig, ax = plt.subplots(figsize=(12, 10))
        sns.heatmap(corr_data, annot=True, fmt='.2f', cmap='coolwarm', center=0,
                   square=True, linewidths=1, cbar_kws={"shrink": 0.8}, ax=ax)
        ax.set_title('Correlation Matrix - Enrollment Features', fontsize=16, fontweight='bold', pad=20)
        plt.tight_layout()
        plt.savefig('outputs/figures/06_correlation_heatmap.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 06_correlation_heatmap.png")
        
        # 2. State vs Enrollments with Growth Rate
        print("\n[2/5] State Performance Analysis...")
        
        state_metrics = self.enrolment_df.groupby('state').agg({
            'total_enrolments': 'sum',
            'enrolment_growth_rate': 'mean'
        }).reset_index()
        state_metrics = state_metrics.sort_values('total_enrolments', ascending=False).head(15)
        
        fig, ax1 = plt.subplots(figsize=(16, 8))
        
        x = np.arange(len(state_metrics))
        ax1.bar(x, state_metrics['total_enrolments'], color='#3498db', alpha=0.7, label='Total Enrollments')
        ax1.set_xlabel('State', fontsize=12)
        ax1.set_ylabel('Total Enrollments', fontsize=12, color='#3498db')
        ax1.tick_params(axis='y', labelcolor='#3498db')
        ax1.set_xticks(x)
        ax1.set_xticklabels(state_metrics['state'], rotation=45, ha='right')
        
        ax2 = ax1.twinx()
        ax2.plot(x, state_metrics['enrolment_growth_rate'], color='#e74c3c', marker='o', 
                linewidth=2, markersize=8, label='Growth Rate')
        ax2.set_ylabel('Average Growth Rate (%)', fontsize=12, color='#e74c3c')
        ax2.tick_params(axis='y', labelcolor='#e74c3c')
        ax2.axhline(y=0, color='black', linestyle='--', alpha=0.3)
        
        plt.title('Top 15 States: Enrollments vs Growth Rate', fontsize=16, fontweight='bold', pad=20)
        fig.legend(loc='upper right', bbox_to_anchor=(0.9, 0.9))
        plt.tight_layout()
        plt.savefig('outputs/figures/07_state_performance.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 07_state_performance.png")
        
        # 3. Center Load vs Enrollments
        print("\n[3/5] Center Load Analysis...")
        
        # Sample data for scatter plot (to avoid overplotting)
        sample_data = self.enrolment_df.sample(min(10000, len(self.enrolment_df)))
        
        fig, ax = plt.subplots(figsize=(12, 8))
        scatter = ax.scatter(sample_data['center_load_index'], sample_data['total_enrolments'],
                           c=sample_data['seasonal_index'], cmap='viridis', alpha=0.6, s=50)
        ax.set_xlabel('Center Load Index', fontsize=12)
        ax.set_ylabel('Total Enrollments', fontsize=12)
        ax.set_title('Center Load vs Enrollments (colored by Seasonal Index)', 
                    fontsize=14, fontweight='bold')
        cbar = plt.colorbar(scatter, ax=ax)
        cbar.set_label('Seasonal Index', fontsize=10)
        plt.tight_layout()
        plt.savefig('outputs/figures/08_center_load_analysis.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 08_center_load_analysis.png")
        
        # 4. Updates vs Enrollments Relationship
        print("\n[4/5] Updates vs Enrollments Relationship...")
        
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # Demographic updates vs enrollments
        state_comp = self.composite_df.groupby('state').agg({
            'total_enrolments': 'sum',
            'total_demo_updates': 'sum',
            'total_bio_updates': 'sum'
        }).reset_index()
        
        axes[0].scatter(state_comp['total_enrolments'], state_comp['total_demo_updates'],
                       s=100, alpha=0.6, color='#FF6B6B')
        axes[0].set_xlabel('Total Enrollments', fontsize=12)
        axes[0].set_ylabel('Total Demographic Updates', fontsize=12)
        axes[0].set_title('Enrollments vs Demographic Updates', fontsize=14, fontweight='bold')
        
        # Add trend line
        z = np.polyfit(state_comp['total_enrolments'], state_comp['total_demo_updates'], 1)
        p = np.poly1d(z)
        axes[0].plot(state_comp['total_enrolments'], p(state_comp['total_enrolments']), 
                    "r--", alpha=0.8, linewidth=2, label=f'Trend: y={z[0]:.2e}x+{z[1]:.2e}')
        axes[0].legend()
        
        # Biometric updates vs enrollments
        axes[1].scatter(state_comp['total_enrolments'], state_comp['total_bio_updates'],
                       s=100, alpha=0.6, color='#4ECDC4')
        axes[1].set_xlabel('Total Enrollments', fontsize=12)
        axes[1].set_ylabel('Total Biometric Updates', fontsize=12)
        axes[1].set_title('Enrollments vs Biometric Updates', fontsize=14, fontweight='bold')
        
        # Add trend line
        z2 = np.polyfit(state_comp['total_enrolments'], state_comp['total_bio_updates'], 1)
        p2 = np.poly1d(z2)
        axes[1].plot(state_comp['total_enrolments'], p2(state_comp['total_enrolments']), 
                    "r--", alpha=0.8, linewidth=2, label=f'Trend: y={z2[0]:.2e}x+{z2[1]:.2e}')
        axes[1].legend()
        
        plt.tight_layout()
        plt.savefig('outputs/figures/09_updates_vs_enrollments.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 09_updates_vs_enrollments.png")
        
        # 5. Time Series Comparison
        print("\n[5/5] Time Series Comparison...")
        
        daily_metrics = self.composite_df.groupby('date').agg({
            'total_enrolments': 'sum',
            'total_demo_updates': 'sum',
            'total_bio_updates': 'sum'
        }).reset_index()
        
        fig, ax = plt.subplots(figsize=(16, 8))
        ax.plot(daily_metrics['date'], daily_metrics['total_enrolments'], 
               label='Enrollments', linewidth=2, color='#3498db')
        ax.plot(daily_metrics['date'], daily_metrics['total_demo_updates'], 
               label='Demographic Updates', linewidth=2, color='#e74c3c')
        ax.plot(daily_metrics['date'], daily_metrics['total_bio_updates'], 
               label='Biometric Updates', linewidth=2, color='#2ecc71')
        
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Count', fontsize=12)
        ax.set_title('Daily Trends: Enrollments vs Updates', fontsize=16, fontweight='bold')
        ax.legend(fontsize=12)
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('outputs/figures/10_time_series_comparison.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 10_time_series_comparison.png")
        
        print("\n✅ Bivariate Analysis Complete")
        return self
    
    def trivariate_analysis(self):
        """Trivariate analysis - three-way relationships"""
        print("\n" + "=" * 80)
        print("TRIVARIATE ANALYSIS")
        print("=" * 80)
        
        # 1. State + Time + Growth (3D visualization)
        print("\n[1/3] State-Time-Growth 3D Analysis...")
        
        # Aggregate by state and month
        self.enrolment_df['year_month'] = self.enrolment_df['date'].dt.to_period('M').astype(str)
        state_time_growth = self.enrolment_df.groupby(['state', 'year_month']).agg({
            'total_enrolments': 'sum',
            'enrolment_growth_rate': 'mean'
        }).reset_index()
        
        # Select top 10 states
        top_states = self.enrolment_df.groupby('state')['total_enrolments'].sum().nlargest(10).index
        state_time_growth = state_time_growth[state_time_growth['state'].isin(top_states)]
        
        # Create interactive 3D plot with plotly
        fig = px.scatter_3d(state_time_growth, 
                           x='year_month', 
                           y='state', 
                           z='total_enrolments',
                           color='enrolment_growth_rate',
                           size='total_enrolments',
                           hover_data=['total_enrolments', 'enrolment_growth_rate'],
                           title='3D Analysis: State × Time × Enrollments (colored by Growth Rate)',
                           labels={'year_month': 'Month', 'state': 'State', 
                                  'total_enrolments': 'Total Enrollments',
                                  'enrolment_growth_rate': 'Growth Rate (%)'},
                           color_continuous_scale='RdYlGn')
        
        fig.update_layout(height=800, font=dict(size=10))
        fig.write_html('outputs/figures/11_3d_state_time_growth.html')
        print("  ✓ Saved: 11_3d_state_time_growth.html (interactive)")
        
        # 2. Seasonality + Updates + Volume
        print("\n[2/3] Seasonality-Updates-Volume Analysis...")
        
        seasonal_analysis = self.composite_df.copy()
        seasonal_analysis['month'] = seasonal_analysis['date'].dt.month
        seasonal_analysis['quarter'] = seasonal_analysis['date'].dt.quarter
        
        monthly_metrics = seasonal_analysis.groupby('month').agg({
            'total_enrolments': 'sum',
            'total_demo_updates': 'sum',
            'total_bio_updates': 'sum'
        }).reset_index()
        
        fig = make_subplots(rows=1, cols=1, specs=[[{'secondary_y': True}]])
        
        fig.add_trace(
            go.Bar(x=monthly_metrics['month'], y=monthly_metrics['total_enrolments'],
                  name='Enrollments', marker_color='#3498db'),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(x=monthly_metrics['month'], y=monthly_metrics['total_demo_updates'],
                      name='Demo Updates', mode='lines+markers', marker_color='#e74c3c',
                      line=dict(width=3)),
            secondary_y=True
        )
        
        fig.add_trace(
            go.Scatter(x=monthly_metrics['month'], y=monthly_metrics['total_bio_updates'],
                      name='Bio Updates', mode='lines+markers', marker_color='#2ecc71',
                      line=dict(width=3)),
            secondary_y=True
        )
        
        fig.update_xaxes(title_text='Month')
        fig.update_yaxes(title_text='Total Enrollments', secondary_y=False)
        fig.update_yaxes(title_text='Total Updates', secondary_y=True)
        fig.update_layout(title='Monthly Seasonality: Enrollments vs Updates',
                         height=600, hovermode='x unified')
        
        fig.write_html('outputs/figures/12_seasonality_analysis.html')
        print("  ✓ Saved: 12_seasonality_analysis.html (interactive)")
        
        # 3. Productivity Bubble Chart (State + Activity + Efficiency)
        print("\n[3/3] Productivity Efficiency Bubble Chart...")
        
        state_productivity = self.composite_df.groupby('state').agg({
            'total_activity': 'sum',
            'productivity_index': 'mean',
            'update_to_enrolment_ratio': 'mean'
        }).reset_index()
        
        fig = px.scatter(state_productivity,
                        x='total_activity',
                        y='productivity_index',
                        size='update_to_enrolment_ratio',
                        color='update_to_enrolment_ratio',
                        hover_name='state',
                        hover_data={'total_activity': ':,.0f',
                                   'productivity_index': ':.3f',
                                   'update_to_enrolment_ratio': ':.3f'},
                        title='State Productivity Analysis: Activity × Efficiency × Update Ratio',
                        labels={'total_activity': 'Total Activity',
                               'productivity_index': 'Productivity Index',
                               'update_to_enrolment_ratio': 'Update-to-Enrollment Ratio'},
                        color_continuous_scale='Viridis',
                        size_max=60)
        
        fig.update_layout(height=700, font=dict(size=12))
        fig.write_html('outputs/figures/13_productivity_bubble.html')
        print("  ✓ Saved: 13_productivity_bubble.html (interactive)")
        
        print("\n✅ Trivariate Analysis Complete")
        return self
    
    def generate_insights(self):
        """Generate key insights from EDA"""
        print("\n" + "=" * 80)
        print("KEY INSIGHTS FROM EXPLORATORY ANALYSIS")
        print("=" * 80)
        
        insights = []
        
        # Top performing state
        top_state = self.enrolment_df.groupby('state')['total_enrolments'].sum().idxmax()
        top_state_count = self.enrolment_df.groupby('state')['total_enrolments'].sum().max()
        insights.append(f"1. {top_state} leads with {top_state_count:,.0f} total enrollments")
        
        # Growth rate insight
        avg_growth = self.enrolment_df['enrolment_growth_rate'].mean()
        insights.append(f"2. Average enrollment growth rate: {avg_growth:.2f}%")
        
        # Peak day
        peak_day = self.enrolment_df.groupby('day_of_week')['total_enrolments'].mean().idxmax()
        days_map = {0: 'Monday', 1: 'Tuesday', 2: 'Wednesday', 3: 'Thursday', 
                   4: 'Friday', 5: 'Saturday', 6: 'Sunday'}
        insights.append(f"3. Peak enrollment day: {days_map[peak_day]}")
        
        # Update ratio
        total_enrol = self.composite_df['total_enrolments'].sum()
        total_demo = self.composite_df['total_demo_updates'].sum()
        ratio = total_demo / total_enrol if total_enrol > 0 else 0
        insights.append(f"4. Update-to-Enrollment ratio: {ratio:.3f}")
        
        # Age group dominance
        age_totals = {
            '0-5 years': self.enrolment_df['age_0_5'].sum(),
            '5-17 years': self.enrolment_df['age_5_17'].sum(),
            '18+ years': self.enrolment_df['age_18_greater'].sum()
        }
        dominant_age = max(age_totals, key=age_totals.get)
        insights.append(f"5. Dominant age group: {dominant_age} ({age_totals[dominant_age]:,.0f} enrollments)")
        
        print("\n📊 Key Findings:")
        for insight in insights:
            print(f"  {insight}")
        
        # Save insights
        with open('outputs/processed_data/eda_insights.txt', 'w') as f:
            f.write("KEY INSIGHTS FROM EXPLORATORY DATA ANALYSIS\n")
            f.write("=" * 80 + "\n\n")
            for insight in insights:
                f.write(insight + "\n")
        
        print("\n✅ Phase 3 Complete: Exploratory Data Analysis")
        return self

if __name__ == "__main__":
    analyzer = ExploratoryAnalyzer()
    analyzer.load_data() \
            .univariate_analysis() \
            .bivariate_analysis() \
            .trivariate_analysis() \
            .generate_insights()
