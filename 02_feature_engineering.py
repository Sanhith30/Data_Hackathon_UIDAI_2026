"""
PHASE 2: Feature Engineering & Advanced Metrics
Smart Aadhaar Intelligence System
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

class FeatureEngineer:
    """Create advanced analytical features for Aadhaar data"""
    
    def __init__(self):
        self.enrolment_df = None
        self.demographic_df = None
        self.biometric_df = None
        
    def load_cleaned_data(self):
        """Load cleaned datasets"""
        print("=" * 80)
        print("PHASE 2: FEATURE ENGINEERING & ADVANCED METRICS")
        print("=" * 80)
        
        self.enrolment_df = pd.read_csv('outputs/processed_data/enrolment_cleaned.csv', parse_dates=['date'])
        self.demographic_df = pd.read_csv('outputs/processed_data/demographic_cleaned.csv', parse_dates=['date'])
        self.biometric_df = pd.read_csv('outputs/processed_data/biometric_cleaned.csv', parse_dates=['date'])
        
        print("\n✓ Loaded cleaned datasets")
        return self
    
    def create_enrolment_features(self):
        """Create advanced features for enrolment data"""
        print("\n[1/3] Engineering Enrolment Features...")
        
        df = self.enrolment_df.copy()
        
        # Total enrollments per record
        df['total_enrolments'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
        
        # Age group proportions
        df['prop_children'] = df['age_0_5'] / (df['total_enrolments'] + 1)
        df['prop_youth'] = df['age_5_17'] / (df['total_enrolments'] + 1)
        df['prop_adults'] = df['age_18_greater'] / (df['total_enrolments'] + 1)
        
        # Temporal features
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['day'] = df['date'].dt.day
        df['day_of_week'] = df['date'].dt.dayofweek
        df['week_of_year'] = df['date'].dt.isocalendar().week
        df['quarter'] = df['date'].dt.quarter
        df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
        
        # Aggregate by date and state for time series features
        daily_state = df.groupby(['date', 'state'])['total_enrolments'].sum().reset_index()
        
        # Enrollment Growth Rate (7-day rolling)
        daily_state = daily_state.sort_values(['state', 'date'])
        daily_state['enrolment_7d_avg'] = daily_state.groupby('state')['total_enrolments'].transform(
            lambda x: x.rolling(window=7, min_periods=1).mean()
        )
        daily_state['enrolment_growth_rate'] = daily_state.groupby('state')['total_enrolments'].pct_change() * 100
        
        # Merge back
        df = df.merge(daily_state[['date', 'state', 'enrolment_7d_avg', 'enrolment_growth_rate']], 
                      on=['date', 'state'], how='left')
        
        # Lag features
        df = df.sort_values(['state', 'district', 'date'])
        df['enrolment_lag_1'] = df.groupby(['state', 'district'])['total_enrolments'].shift(1)
        df['enrolment_lag_7'] = df.groupby(['state', 'district'])['total_enrolments'].shift(7)
        
        # Seasonal Index (monthly average / overall average)
        monthly_avg = df.groupby('month')['total_enrolments'].transform('mean')
        overall_avg = df['total_enrolments'].mean()
        df['seasonal_index'] = monthly_avg / overall_avg
        
        # Center Load Index (enrollments per pincode)
        pincode_load = df.groupby('pincode')['total_enrolments'].transform('sum')
        df['center_load_index'] = pincode_load / df['total_enrolments'].max()
        
        print(f"  ✓ Created {len(df.columns) - len(self.enrolment_df.columns)} new features")
        print(f"  → New features: total_enrolments, prop_*, temporal features, growth_rate, lag features, indices")
        
        self.enrolment_df = df
        return self
    
    def create_demographic_features(self):
        """Create advanced features for demographic update data"""
        print("\n[2/3] Engineering Demographic Features...")
        
        df = self.demographic_df.copy()
        
        # Total updates per record
        df['total_demo_updates'] = df['demo_age_5_17'] + df['demo_age_17_']
        
        # Age group proportions
        df['prop_youth_updates'] = df['demo_age_5_17'] / (df['total_demo_updates'] + 1)
        df['prop_adult_updates'] = df['demo_age_17_'] / (df['total_demo_updates'] + 1)
        
        # Temporal features
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['day'] = df['date'].dt.day
        df['day_of_week'] = df['date'].dt.dayofweek
        df['week_of_year'] = df['date'].dt.isocalendar().week
        df['quarter'] = df['date'].dt.quarter
        
        # Update Intensity Ratio (updates per day per state)
        daily_state = df.groupby(['date', 'state'])['total_demo_updates'].sum().reset_index()
        daily_state = daily_state.sort_values(['state', 'date'])
        daily_state['update_intensity_7d'] = daily_state.groupby('state')['total_demo_updates'].transform(
            lambda x: x.rolling(window=7, min_periods=1).mean()
        )
        
        df = df.merge(daily_state[['date', 'state', 'update_intensity_7d']], 
                      on=['date', 'state'], how='left')
        
        # Update growth rate
        df = df.sort_values(['state', 'district', 'date'])
        df['update_growth_rate'] = df.groupby(['state', 'district'])['total_demo_updates'].pct_change() * 100
        
        print(f"  ✓ Created {len(df.columns) - len(self.demographic_df.columns)} new features")
        print(f"  → New features: total_demo_updates, proportions, temporal, intensity, growth_rate")
        
        self.demographic_df = df
        return self
    
    def create_biometric_features(self):
        """Create advanced features for biometric update data"""
        print("\n[3/3] Engineering Biometric Features...")
        
        df = self.biometric_df.copy()
        
        # Total biometric updates
        df['total_bio_updates'] = df['bio_age_5_17'] + df['bio_age_17_']
        
        # Age group proportions
        df['prop_youth_bio'] = df['bio_age_5_17'] / (df['total_bio_updates'] + 1)
        df['prop_adult_bio'] = df['bio_age_17_'] / (df['total_bio_updates'] + 1)
        
        # Temporal features
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['day'] = df['date'].dt.day
        df['day_of_week'] = df['date'].dt.dayofweek
        df['week_of_year'] = df['date'].dt.isocalendar().week
        df['quarter'] = df['date'].dt.quarter
        
        # Biometric Update Intensity
        daily_state = df.groupby(['date', 'state'])['total_bio_updates'].sum().reset_index()
        daily_state = daily_state.sort_values(['state', 'date'])
        daily_state['bio_intensity_7d'] = daily_state.groupby('state')['total_bio_updates'].transform(
            lambda x: x.rolling(window=7, min_periods=1).mean()
        )
        
        df = df.merge(daily_state[['date', 'state', 'bio_intensity_7d']], 
                      on=['date', 'state'], how='left')
        
        # Rejection Risk Index (high updates might indicate issues)
        state_avg = df.groupby('state')['total_bio_updates'].transform('mean')
        df['rejection_risk_index'] = df['total_bio_updates'] / (state_avg + 1)
        
        print(f"  ✓ Created {len(df.columns) - len(self.biometric_df.columns)} new features")
        print(f"  → New features: total_bio_updates, proportions, temporal, intensity, rejection_risk")
        
        self.biometric_df = df
        return self
    
    def create_composite_metrics(self):
        """Create composite metrics across datasets"""
        print("\n" + "=" * 80)
        print("CREATING COMPOSITE METRICS")
        print("=" * 80)
        
        # Aggregate all datasets by date and state
        enrol_agg = self.enrolment_df.groupby(['date', 'state']).agg({
            'total_enrolments': 'sum',
            'enrolment_growth_rate': 'mean'
        }).reset_index()
        
        demo_agg = self.demographic_df.groupby(['date', 'state']).agg({
            'total_demo_updates': 'sum'
        }).reset_index()
        
        bio_agg = self.biometric_df.groupby(['date', 'state']).agg({
            'total_bio_updates': 'sum'
        }).reset_index()
        
        # Merge all
        composite = enrol_agg.merge(demo_agg, on=['date', 'state'], how='outer')
        composite = composite.merge(bio_agg, on=['date', 'state'], how='outer')
        composite = composite.fillna(0)
        
        # Composite metrics
        composite['update_to_enrolment_ratio'] = composite['total_demo_updates'] / (composite['total_enrolments'] + 1)
        composite['bio_to_demo_ratio'] = composite['total_bio_updates'] / (composite['total_demo_updates'] + 1)
        composite['total_activity'] = composite['total_enrolments'] + composite['total_demo_updates'] + composite['total_bio_updates']
        
        # Operator Productivity Index (total activity per day)
        composite['productivity_index'] = composite['total_activity'] / composite['total_activity'].max()
        
        composite.to_csv('outputs/processed_data/composite_metrics.csv', index=False)
        print("  ✓ Created composite metrics dataset")
        print(f"  → Metrics: update_ratios, activity, productivity_index")
        
        return self
    
    def save_engineered_data(self):
        """Save feature-engineered datasets"""
        print("\n" + "=" * 80)
        print("SAVING FEATURE-ENGINEERED DATA")
        print("=" * 80)
        
        self.enrolment_df.to_csv('outputs/processed_data/enrolment_featured.csv', index=False)
        print("  ✓ Saved: enrolment_featured.csv")
        
        self.demographic_df.to_csv('outputs/processed_data/demographic_featured.csv', index=False)
        print("  ✓ Saved: demographic_featured.csv")
        
        self.biometric_df.to_csv('outputs/processed_data/biometric_featured.csv', index=False)
        print("  ✓ Saved: biometric_featured.csv")
        
        print("\n✅ Phase 2 Complete: Feature Engineering")
        
        return self
    
    def print_feature_summary(self):
        """Print summary of created features"""
        print("\n" + "=" * 80)
        print("FEATURE ENGINEERING SUMMARY")
        print("=" * 80)
        
        print("\n📊 Mathematical Definitions:")
        print("-" * 80)
        
        formulas = [
            ("Enrollment Growth Rate", "((E_t - E_{t-1}) / E_{t-1}) × 100"),
            ("Seasonal Index", "Monthly_Avg / Overall_Avg"),
            ("Center Load Index", "Total_Pincode_Enrollments / Max_Enrollments"),
            ("Update Intensity Ratio", "Total_Updates / Days"),
            ("Rejection Risk Index", "Updates / State_Average_Updates"),
            ("Productivity Index", "Total_Activity / Max_Activity"),
            ("Update-to-Enrollment Ratio", "Demographic_Updates / Enrollments")
        ]
        
        for name, formula in formulas:
            print(f"\n{name}:")
            print(f"  Formula: {formula}")
        
        print("\n" + "=" * 80)

if __name__ == "__main__":
    engineer = FeatureEngineer()
    engineer.load_cleaned_data() \
            .create_enrolment_features() \
            .create_demographic_features() \
            .create_biometric_features() \
            .create_composite_metrics() \
            .save_engineered_data() \
            .print_feature_summary()
