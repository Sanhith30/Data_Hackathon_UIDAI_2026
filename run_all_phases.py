"""
Master Execution Script
Smart Aadhaar Intelligence System

Executes all analysis phases sequentially
"""

import sys
import time
from datetime import datetime

def print_header():
    """Print project header"""
    print("\n" + "=" * 80)
    print(" " * 15 + "SMART AADHAAR INTELLIGENCE SYSTEM")
    print(" " * 10 + "Unlocking Societal Trends, Operational Efficiency")
    print(" " * 20 + "& Predictive Governance")
    print("=" * 80)
    print(f"\nExecution Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80 + "\n")

def run_phase(phase_num, phase_name, script_name):
    """Execute a single phase"""
    print(f"\n{'='*80}")
    print(f"EXECUTING PHASE {phase_num}: {phase_name}")
    print(f"{'='*80}\n")
    
    start_time = time.time()
    
    try:
        # Import and run the module
        if phase_num == 1:
            from importlib import import_module
            module = import_module('01_data_ingestion_quality')
            loader = module.AadhaarDataLoader()
            loader.load_datasets() \
                  .display_schema() \
                  .perform_quality_checks() \
                  .clean_data() \
                  .generate_quality_report() \
                  .save_cleaned_data()
        
        elif phase_num == 2:
            from importlib import import_module
            module = import_module('02_feature_engineering')
            engineer = module.FeatureEngineer()
            engineer.load_cleaned_data() \
                    .create_enrolment_features() \
                    .create_demographic_features() \
                    .create_biometric_features() \
                    .create_composite_metrics() \
                    .save_engineered_data() \
                    .print_feature_summary()
        
        elif phase_num == 3:
            from importlib import import_module
            module = import_module('03_exploratory_analysis')
            analyzer = module.ExploratoryAnalyzer()
            analyzer.load_data() \
                    .univariate_analysis() \
                    .bivariate_analysis() \
                    .trivariate_analysis() \
                    .generate_insights()
        
        elif phase_num == 4:
            from importlib import import_module
            module = import_module('04_anomaly_detection')
            detector = module.AnomalyDetector()
            detector.load_data() \
                    .rolling_zscore_detection() \
                    .isolation_forest_detection() \
                    .changepoint_detection() \
                    .generate_anomaly_report()
        
        elif phase_num == 5:
            from importlib import import_module
            module = import_module('05_predictive_modeling')
            modeler = module.PredictiveModeler()
            modeler.load_data() \
                   .prepare_time_series() \
                   .prophet_forecast() \
                   .arima_forecast() \
                   .capacity_planning_analysis() \
                   .generate_forecast_report()
        
        elif phase_num == 6:
            from importlib import import_module
            module = import_module('06_report_generation')
            generator = module.ReportGenerator()
            generator.generate_markdown_report()
        
        elapsed_time = time.time() - start_time
        print(f"\n✅ Phase {phase_num} completed in {elapsed_time:.2f} seconds")
        return True
        
    except Exception as e:
        print(f"\n❌ Error in Phase {phase_num}: {str(e)}")
        print(f"Traceback: {sys.exc_info()}")
        return False

def main():
    """Main execution function"""
    print_header()
    
    phases = [
        (1, "Data Ingestion & Quality Assurance", "01_data_ingestion_quality.py"),
        (2, "Feature Engineering & Metrics", "02_feature_engineering.py"),
        (3, "Exploratory Data Analysis", "03_exploratory_analysis.py"),
        (4, "Anomaly Detection", "04_anomaly_detection.py"),
        (5, "Predictive Modeling & Forecasting", "05_predictive_modeling.py"),
        (6, "Report Generation", "06_report_generation.py")
    ]
    
    total_start = time.time()
    successful_phases = 0
    
    for phase_num, phase_name, script_name in phases:
        success = run_phase(phase_num, phase_name, script_name)
        if success:
            successful_phases += 1
        else:
            print(f"\n⚠️ Phase {phase_num} failed. Continuing with next phase...")
    
    total_elapsed = time.time() - total_start
    
    # Final summary
    print("\n" + "=" * 80)
    print("EXECUTION SUMMARY")
    print("=" * 80)
    print(f"\nTotal Phases: {len(phases)}")
    print(f"Successful: {successful_phases}")
    print(f"Failed: {len(phases) - successful_phases}")
    print(f"Total Execution Time: {total_elapsed:.2f} seconds ({total_elapsed/60:.2f} minutes)")
    print(f"\nCompleted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if successful_phases == len(phases):
        print("\n🏆 ALL PHASES COMPLETED SUCCESSFULLY!")
        print("\n📊 Your competition-winning analysis is ready!")
        print("\n📁 Check outputs/ directory for:")
        print("   - figures/ : All visualizations")
        print("   - processed_data/ : Cleaned data and metrics")
        print("   - reports/ : Comprehensive report (Markdown & Text)")
        print("\n🎯 Next Steps:")
        print("   1. Review: outputs/reports/COMPREHENSIVE_REPORT.md")
        print("   2. Convert to PDF using pandoc or online tool")
        print("   3. Prepare presentation from key findings")
        print("   4. Submit to hackathon!")
    else:
        print("\n⚠️ Some phases encountered errors. Please review the logs above.")
    
    print("\n" + "=" * 80 + "\n")

if __name__ == "__main__":
    main()
