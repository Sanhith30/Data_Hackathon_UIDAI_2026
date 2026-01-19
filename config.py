"""
Configuration file for Smart Aadhaar Intelligence System
"""

# Data paths
ENROLMENT_DATA_PATH = "api_data_aadhar_enrolment/"
DEMOGRAPHIC_DATA_PATH = "api_data_aadhar_demographic/"
BIOMETRIC_DATA_PATH = "api_data_aadhar_biometric/"

# Output paths
OUTPUT_DIR = "outputs/"
FIGURES_DIR = "outputs/figures/"
REPORTS_DIR = "outputs/reports/"
DATA_DIR = "outputs/processed_data/"

# Analysis parameters
OUTLIER_THRESHOLD_ZSCORE = 3
OUTLIER_THRESHOLD_IQR = 1.5
ROLLING_WINDOW = 7  # days
FORECAST_PERIODS = 180  # 6 months

# Visualization settings
FIGURE_SIZE = (14, 8)
DPI = 300
COLOR_PALETTE = "viridis"
STYLE = "seaborn-v0_8-darkgrid"

# Statistical thresholds
CONFIDENCE_LEVEL = 0.95
SIGNIFICANCE_LEVEL = 0.05
