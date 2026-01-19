"""
PHASE 1: Data Ingestion & Quality Assurance
Smart Aadhaar Intelligence System
"""

import pandas as pd
import numpy as np
import glob
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class AadhaarDataLoader:
    """Load and perform quality checks on Aadhaar datasets"""
    
    def __init__(self):
        self.enrolment_df = None
        self.demographic_df = None
        self.biometric_df = None
        self.quality_report = {}
        
    def load_datasets(self):
        """Load all CSV files from each dataset category"""
        print("=" * 80)
        print("PHASE 1: DATA INGESTION & QUALITY ASSURANCE")
        print("=" * 80)
        
        # Load Enrolment Data
        print("\n[1/3] Loading Aadhaar Enrolment Data...")
        enrolment_files = glob.glob("api_data_aadhar_enrolment/*.csv")
        enrolment_dfs = []
        for file in enrolment_files:
            df = pd.read_csv(file)
            enrolment_dfs.append(df)
            print(f"  ✓ Loaded: {os.path.basename(file)} ({len(df):,} records)")
        self.enrolment_df = pd.concat(enrolment_dfs, ignore_index=True)
        print(f"  → Total Enrolment Records: {len(self.enrolment_df):,}")
        
        # Load Demographic Update Data
        print("\n[2/3] Loading Aadhaar Demographic Update Data...")
        demographic_files = glob.glob("api_data_aadhar_demographic/*.csv")
        demographic_dfs = []
        for file in demographic_files:
            df = pd.read_csv(file)
            demographic_dfs.append(df)
            print(f"  ✓ Loaded: {os.path.basename(file)} ({len(df):,} records)")
        self.demographic_df = pd.concat(demographic_dfs, ignore_index=True)
        print(f"  → Total Demographic Records: {len(self.demographic_df):,}")
        
        # Load Biometric Update Data
        print("\n[3/3] Loading Aadhaar Biometric Update Data...")
        biometric_files = glob.glob("api_data_aadhar_biometric/*.csv")
        biometric_dfs = []
        for file in biometric_files:
            df = pd.read_csv(file)
            biometric_dfs.append(df)
            print(f"  ✓ Loaded: {os.path.basename(file)} ({len(df):,} records)")
        self.biometric_df = pd.concat(biometric_dfs, ignore_index=True)
        print(f"  → Total Biometric Records: {len(self.biometric_df):,}")
        
        return self
    
    def display_schema(self):
        """Display schema and data types for all datasets"""
        print("\n" + "=" * 80)
        print("DATASET SCHEMAS")
        print("=" * 80)
        
        datasets = {
            'Enrolment': self.enrolment_df,
            'Demographic': self.demographic_df,
            'Biometric': self.biometric_df
        }
        
        for name, df in datasets.items():
            print(f"\n{name} Dataset Schema:")
            print("-" * 80)
            schema_info = pd.DataFrame({
                'Column': df.columns,
                'Data Type': df.dtypes.values,
                'Non-Null Count': df.count().values,
                'Null Count': df.isnull().sum().values,
                'Null %': (df.isnull().sum() / len(df) * 100).round(2).values
            })
            print(schema_info.to_string(index=False))
            print(f"\nShape: {df.shape[0]:,} rows × {df.shape[1]} columns")
        
        return self
    
    def perform_quality_checks(self):
        """Comprehensive data quality assessment"""
        print("\n" + "=" * 80)
        print("DATA QUALITY ASSESSMENT")
        print("=" * 80)
        
        datasets = {
            'Enrolment': self.enrolment_df,
            'Demographic': self.demographic_df,
            'Biometric': self.biometric_df
        }
        
        quality_results = []
        
        for name, df in datasets.items():
            print(f"\n{name} Dataset Quality Checks:")
            print("-" * 80)
            
            # Missing values
            missing_pct = (df.isnull().sum().sum() / (df.shape[0] * df.shape[1]) * 100)
            print(f"  Missing Values: {missing_pct:.2f}%")
            
            # Duplicates
            duplicates = df.duplicated().sum()
            dup_pct = (duplicates / len(df) * 100)
            print(f"  Duplicate Rows: {duplicates:,} ({dup_pct:.2f}%)")
            
            # Date range (create a copy to avoid modifying original)
            df_temp = df.copy()
            df_temp['date'] = pd.to_datetime(df_temp['date'], format='%d-%m-%Y', errors='coerce')
            date_range = f"{df_temp['date'].min()} to {df_temp['date'].max()}"
            print(f"  Date Range: {date_range}")
            
            # Unique states
            unique_states = df['state'].nunique()
            print(f"  Unique States: {unique_states}")
            
            # Unique districts
            unique_districts = df['district'].nunique()
            print(f"  Unique Districts: {unique_districts}")
            
            # Unique pincodes
            unique_pincodes = df['pincode'].nunique()
            print(f"  Unique Pincodes: {unique_pincodes}")
            
            quality_results.append({
                'Dataset': name,
                'Total Records': len(df),
                'Missing %': round(missing_pct, 2),
                'Duplicates': duplicates,
                'Duplicate %': round(dup_pct, 2),
                'Date Range': date_range,
                'Unique States': unique_states,
                'Unique Districts': unique_districts,
                'Unique Pincodes': unique_pincodes
            })
        
        self.quality_report = pd.DataFrame(quality_results)
        return self
    
    def clean_data(self):
        """Clean and standardize all datasets"""
        print("\n" + "=" * 80)
        print("DATA CLEANING & STANDARDIZATION")
        print("=" * 80)
        
        datasets = {
            'enrolment': self.enrolment_df,
            'demographic': self.demographic_df,
            'biometric': self.biometric_df
        }
        
        for name, df in datasets.items():
            print(f"\n{name.capitalize()} Dataset:")
            initial_rows = len(df)
            
            # Convert date
            df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y', errors='coerce')
            
            # Remove rows with invalid dates
            df = df.dropna(subset=['date'])
            
            # Remove duplicates
            df = df.drop_duplicates()
            
            # Standardize text columns
            df['state'] = df['state'].str.strip().str.title()
            df['district'] = df['district'].str.strip().str.title()
            
            # Handle missing pincodes
            df['pincode'] = df['pincode'].fillna(0).astype(int)
            
            # Fill numeric columns with 0
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            df[numeric_cols] = df[numeric_cols].fillna(0)
            
            final_rows = len(df)
            removed = initial_rows - final_rows
            
            print(f"  Initial rows: {initial_rows:,}")
            print(f"  Final rows: {final_rows:,}")
            print(f"  Removed: {removed:,} ({removed/initial_rows*100:.2f}%)")
            
            # Update the dataframe
            if name == 'enrolment':
                self.enrolment_df = df
            elif name == 'demographic':
                self.demographic_df = df
            else:
                self.biometric_df = df
        
        return self
    
    def detect_outliers(self, df, columns):
        """Detect outliers using IQR and Z-score methods"""
        outliers_report = {}
        
        for col in columns:
            if col in df.columns:
                # IQR method
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                iqr_outliers = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
                
                # Z-score method
                z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                z_outliers = (z_scores > 3).sum()
                
                outliers_report[col] = {
                    'IQR_Outliers': iqr_outliers,
                    'IQR_Pct': round(iqr_outliers / len(df) * 100, 2),
                    'Z_Outliers': z_outliers,
                    'Z_Pct': round(z_outliers / len(df) * 100, 2)
                }
        
        return pd.DataFrame(outliers_report).T
    
    def generate_quality_report(self):
        """Generate comprehensive quality report"""
        print("\n" + "=" * 80)
        print("OUTLIER DETECTION")
        print("=" * 80)
        
        # Enrolment outliers
        print("\nEnrolment Dataset Outliers:")
        enrol_cols = ['age_0_5', 'age_5_17', 'age_18_greater']
        enrol_outliers = self.detect_outliers(self.enrolment_df, enrol_cols)
        print(enrol_outliers)
        
        # Demographic outliers
        print("\nDemographic Dataset Outliers:")
        demo_cols = ['demo_age_5_17', 'demo_age_17_']
        demo_outliers = self.detect_outliers(self.demographic_df, demo_cols)
        print(demo_outliers)
        
        # Biometric outliers
        print("\nBiometric Dataset Outliers:")
        bio_cols = ['bio_age_5_17', 'bio_age_17_']
        bio_outliers = self.detect_outliers(self.biometric_df, bio_cols)
        print(bio_outliers)
        
        print("\n" + "=" * 80)
        print("DATA QUALITY SUMMARY")
        print("=" * 80)
        print(self.quality_report.to_string(index=False))
        
        return self
    
    def save_cleaned_data(self):
        """Save cleaned datasets"""
        os.makedirs('outputs/processed_data', exist_ok=True)
        
        print("\n" + "=" * 80)
        print("SAVING CLEANED DATA")
        print("=" * 80)
        
        self.enrolment_df.to_csv('outputs/processed_data/enrolment_cleaned.csv', index=False)
        print("  ✓ Saved: enrolment_cleaned.csv")
        
        self.demographic_df.to_csv('outputs/processed_data/demographic_cleaned.csv', index=False)
        print("  ✓ Saved: demographic_cleaned.csv")
        
        self.biometric_df.to_csv('outputs/processed_data/biometric_cleaned.csv', index=False)
        print("  ✓ Saved: biometric_cleaned.csv")
        
        self.quality_report.to_csv('outputs/processed_data/quality_report.csv', index=False)
        print("  ✓ Saved: quality_report.csv")
        
        print("\n✅ Phase 1 Complete: Data Ingestion & Quality Assurance")
        
        return self

if __name__ == "__main__":
    loader = AadhaarDataLoader()
    loader.load_datasets() \
          .display_schema() \
          .perform_quality_checks() \
          .clean_data() \
          .generate_quality_report() \
          .save_cleaned_data()
