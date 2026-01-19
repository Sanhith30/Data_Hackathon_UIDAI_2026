"""
PHASE 5: Predictive Modeling & Forecasting
Smart Aadhaar Intelligence System
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from prophet import Prophet
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_squared_error, mean_absolute_error, mean_absolute_percentage_error
import warnings
warnings.filterwarnings('ignore')

class PredictiveModeler:
    """Build forecasting models for Aadhaar enrollment demand"""
    
    def __init__(self):
        self.composite_df = None
        self.forecast_results = {}
        
    def load_data(self):
        """Load composite metrics data"""
        print("=" * 80)
        print("PHASE 5: PREDICTIVE MODELING & FORECASTING")
        print("=" * 80)
        
        self.composite_df = pd.read_csv('outputs/processed_data/composite_metrics.csv', parse_dates=['date'])
        print("\n✓ Loaded composite metrics data")
        return self
    
    def prepare_time_series(self):
        """Prepare time series data for modeling"""
        print("\n[1/4] Preparing Time Series Data...")
        
        # Aggregate by date
        self.daily_ts = self.composite_df.groupby('date').agg({
            'total_enrolments': 'sum',
            'total_demo_updates': 'sum',
            'total_bio_updates': 'sum',
            'total_activity': 'sum'
        }).reset_index()
        
        self.daily_ts = self.daily_ts.sort_values('date')
        
        print(f"  ✓ Prepared time series: {len(self.daily_ts)} days")
        print(f"  Date range: {self.daily_ts['date'].min()} to {self.daily_ts['date'].max()}")
        
        return self
    
    def prophet_forecast(self):
        """Forecast using Facebook Prophet"""
        print("\n[2/4] Prophet Forecasting Model...")
        
        # Prepare data for Prophet
        prophet_df = self.daily_ts[['date', 'total_enrolments']].copy()
        prophet_df.columns = ['ds', 'y']
        
        # Split train/test (80/20)
        split_idx = int(len(prophet_df) * 0.8)
        train_df = prophet_df[:split_idx]
        test_df = prophet_df[split_idx:]
        
        print(f"  Training set: {len(train_df)} days")
        print(f"  Test set: {len(test_df)} days")
        
        # Train Prophet model
        model = Prophet(
            daily_seasonality=True,
            weekly_seasonality=True,
            yearly_seasonality=False,
            changepoint_prior_scale=0.05
        )
        model.fit(train_df)
        
        # Make predictions on test set
        future_test = test_df[['ds']]
        forecast_test = model.predict(future_test)
        
        # Calculate metrics
        y_true = test_df['y'].values
        y_pred = forecast_test['yhat'].values
        
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        mae = mean_absolute_error(y_true, y_pred)
        mape = mean_absolute_percentage_error(y_true, y_pred) * 100
        
        print(f"\n  Model Performance on Test Set:")
        print(f"    RMSE: {rmse:.2f}")
        print(f"    MAE: {mae:.2f}")
        print(f"    MAPE: {mape:.2f}%")
        
        # Forecast future 180 days
        future = model.make_future_dataframe(periods=180)
        forecast = model.predict(future)
        
        # Visualize
        fig, axes = plt.subplots(2, 1, figsize=(16, 12))
        
        # Historical + Forecast
        axes[0].plot(prophet_df['ds'], prophet_df['y'], label='Historical', linewidth=2, color='#3498db')
        axes[0].plot(forecast['ds'], forecast['yhat'], label='Forecast', linewidth=2, color='#e74c3c', linestyle='--')
        axes[0].fill_between(forecast['ds'], forecast['yhat_lower'], forecast['yhat_upper'], 
                            alpha=0.3, color='#e74c3c', label='Confidence Interval')
        axes[0].axvline(x=prophet_df['ds'].max(), color='black', linestyle=':', linewidth=2, label='Forecast Start')
        axes[0].set_title('Prophet Forecast: Total Enrollments (Next 6 Months)', fontsize=14, fontweight='bold')
        axes[0].set_xlabel('Date')
        axes[0].set_ylabel('Total Enrollments')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Components
        # Weekly seasonality
        weekly_comp = forecast[['ds', 'weekly']].copy()
        weekly_comp['day_of_week'] = weekly_comp['ds'].dt.dayofweek
        weekly_avg = weekly_comp.groupby('day_of_week')['weekly'].mean()
        
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        axes[1].bar(days, weekly_avg.values, color='#2ecc71', edgecolor='black')
        axes[1].set_title('Weekly Seasonality Pattern', fontsize=14, fontweight='bold')
        axes[1].set_ylabel('Effect on Enrollments')
        axes[1].axhline(y=0, color='black', linestyle='-', linewidth=1)
        axes[1].grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig('outputs/figures/17_prophet_forecast.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("  ✓ Saved: 17_prophet_forecast.png")
        
        # Save forecast
        forecast_future = forecast[forecast['ds'] > prophet_df['ds'].max()][['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
        forecast_future.columns = ['date', 'forecast', 'lower_bound', 'upper_bound']
        forecast_future.to_csv('outputs/processed_data/prophet_forecast.csv', index=False)
        
        self.forecast_results['prophet'] = {
            'rmse': rmse,
            'mae': mae,
            'mape': mape,
            'forecast': forecast_future
        }
        
        return self
    
    def arima_forecast(self):
        """Forecast using ARIMA model"""
        print("\n[3/4] ARIMA Forecasting Model...")
        
        ts_data = self.daily_ts['total_enrolments'].values
        
        # Split train/test
        split_idx = int(len(ts_data) * 0.8)
        train_data = ts_data[:split_idx]
        test_data = ts_data[split_idx:]
        
        try:
            # Fit ARIMA model (p=5, d=1, q=2)
            model = ARIMA(train_data, order=(5, 1, 2))
            fitted_model = model.fit()
            
            # Forecast test period
            forecast_test = fitted_model.forecast(steps=len(test_data))
            
            # Calculate metrics
            rmse = np.sqrt(mean_squared_error(test_data, forecast_test))
            mae = mean_absolute_error(test_data, forecast_test)
            mape = mean_absolute_percentage_error(test_data, forecast_test) * 100
            
            print(f"\n  Model Performance on Test Set:")
            print(f"    RMSE: {rmse:.2f}")
            print(f"    MAE: {mae:.2f}")
            print(f"    MAPE: {mape:.2f}%")
            
            # Refit on full data and forecast 180 days
            full_model = ARIMA(ts_data, order=(5, 1, 2))
            full_fitted = full_model.fit()
            forecast_future = full_fitted.forecast(steps=180)
            
            # Create forecast dates
            last_date = self.daily_ts['date'].max()
            forecast_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=180, freq='D')
            
            # Visualize
            fig, ax = plt.subplots(figsize=(16, 8))
            
            # Historical data
            ax.plot(self.daily_ts['date'], ts_data, label='Historical', linewidth=2, color='#3498db')
            
            # Forecast
            ax.plot(forecast_dates, forecast_future, label='ARIMA Forecast', 
                   linewidth=2, color='#e74c3c', linestyle='--')
            
            # Confidence interval (approximate)
            std_error = np.std(test_data - forecast_test)
            ax.fill_between(forecast_dates, 
                           forecast_future - 1.96*std_error,
                           forecast_future + 1.96*std_error,
                           alpha=0.3, color='#e74c3c', label='95% CI')
            
            ax.axvline(x=last_date, color='black', linestyle=':', linewidth=2, label='Forecast Start')
            ax.set_title('ARIMA(5,1,2) Forecast: Total Enrollments (Next 6 Months)', 
                        fontsize=14, fontweight='bold')
            ax.set_xlabel('Date')
            ax.set_ylabel('Total Enrollments')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            plt.savefig('outputs/figures/18_arima_forecast.png', dpi=300, bbox_inches='tight')
            plt.close()
            print("  ✓ Saved: 18_arima_forecast.png")
            
            # Save forecast
            arima_forecast_df = pd.DataFrame({
                'date': forecast_dates,
                'forecast': forecast_future,
                'lower_bound': forecast_future - 1.96*std_error,
                'upper_bound': forecast_future + 1.96*std_error
            })
            arima_forecast_df.to_csv('outputs/processed_data/arima_forecast.csv', index=False)
            
            self.forecast_results['arima'] = {
                'rmse': rmse,
                'mae': mae,
                'mape': mape,
                'forecast': arima_forecast_df
            }
            
        except Exception as e:
            print(f"  ⚠ ARIMA model failed: {str(e)}")
            print("  Continuing with Prophet forecast only...")
        
        return self
    
    def capacity_planning_analysis(self):
        """Generate capacity planning insights"""
        print("\n[4/4] Capacity Planning Analysis...")
        
        if 'prophet' in self.forecast_results:
            forecast_df = self.forecast_results['prophet']['forecast']
            
            # Calculate statistics
            avg_forecast = forecast_df['forecast'].mean()
            max_forecast = forecast_df['forecast'].max()
            min_forecast = forecast_df['forecast'].min()
            
            # Current capacity (based on historical max)
            current_max = self.daily_ts['total_enrolments'].max()
            
            # Capacity gap
            capacity_gap = max_forecast - current_max
            capacity_gap_pct = (capacity_gap / current_max) * 100
            
            print(f"\n  📊 Forecast Statistics (Next 6 Months):")
            print(f"    Average Daily Enrollments: {avg_forecast:,.0f}")
            print(f"    Peak Daily Enrollments: {max_forecast:,.0f}")
            print(f"    Minimum Daily Enrollments: {min_forecast:,.0f}")
            
            print(f"\n  🏗️ Capacity Planning:")
            print(f"    Current Peak Capacity: {current_max:,.0f}")
            print(f"    Forecasted Peak Demand: {max_forecast:,.0f}")
            
            if capacity_gap > 0:
                print(f"    ⚠️ Capacity Gap: {capacity_gap:,.0f} ({capacity_gap_pct:.1f}% increase needed)")
                print(f"    Recommendation: Scale up infrastructure by {capacity_gap_pct:.1f}%")
            else:
                print(f"    ✓ Current capacity sufficient")
            
            # Monthly projections
            forecast_df['month'] = forecast_df['date'].dt.to_period('M')
            monthly_forecast = forecast_df.groupby('month')['forecast'].sum()
            
            print(f"\n  📅 Monthly Enrollment Projections:")
            for month, value in monthly_forecast.items():
                print(f"    {month}: {value:,.0f} enrollments")
            
            # Visualize capacity planning
            fig, axes = plt.subplots(2, 1, figsize=(16, 10))
            
            # Daily capacity vs forecast
            axes[0].axhline(y=current_max, color='green', linestyle='--', linewidth=2, 
                           label=f'Current Peak Capacity: {current_max:,.0f}')
            axes[0].plot(forecast_df['date'], forecast_df['forecast'], 
                        linewidth=2, color='#e74c3c', label='Forecasted Demand')
            axes[0].fill_between(forecast_df['date'], 
                                forecast_df['lower_bound'], 
                                forecast_df['upper_bound'],
                                alpha=0.3, color='#e74c3c')
            
            if capacity_gap > 0:
                axes[0].axhline(y=max_forecast, color='red', linestyle=':', linewidth=2,
                               label=f'Required Capacity: {max_forecast:,.0f}')
                axes[0].fill_between(forecast_df['date'], current_max, max_forecast,
                                    alpha=0.2, color='red', label='Capacity Gap')
            
            axes[0].set_title('Capacity Planning: Current vs Forecasted Demand', 
                             fontsize=14, fontweight='bold')
            axes[0].set_ylabel('Daily Enrollments')
            axes[0].legend()
            axes[0].grid(True, alpha=0.3)
            
            # Monthly projections
            axes[1].bar(range(len(monthly_forecast)), monthly_forecast.values, 
                       color='#3498db', edgecolor='black', alpha=0.7)
            axes[1].set_xticks(range(len(monthly_forecast)))
            axes[1].set_xticklabels([str(m) for m in monthly_forecast.index], rotation=45)
            axes[1].set_title('Monthly Enrollment Projections', fontsize=14, fontweight='bold')
            axes[1].set_ylabel('Total Enrollments')
            axes[1].set_xlabel('Month')
            
            for i, v in enumerate(monthly_forecast.values):
                axes[1].text(i, v, f'{v:,.0f}', ha='center', va='bottom')
            
            plt.tight_layout()
            plt.savefig('outputs/figures/19_capacity_planning.png', dpi=300, bbox_inches='tight')
            plt.close()
            print("\n  ✓ Saved: 19_capacity_planning.png")
        
        return self
    
    def generate_forecast_report(self):
        """Generate comprehensive forecast report"""
        print("\n" + "=" * 80)
        print("FORECASTING SUMMARY")
        print("=" * 80)
        
        print("\n📊 Model Performance Comparison:")
        for model_name, results in self.forecast_results.items():
            print(f"\n  {model_name.upper()} Model:")
            print(f"    RMSE: {results['rmse']:.2f}")
            print(f"    MAE: {results['mae']:.2f}")
            print(f"    MAPE: {results['mape']:.2f}%")
        
        print("\n🎯 Key Insights for Decision Making:")
        print("  1. Forecasts enable proactive resource allocation")
        print("  2. Capacity gaps identified for infrastructure planning")
        print("  3. Monthly projections support budget planning")
        print("  4. Seasonal patterns inform staffing decisions")
        
        print("\n✅ Phase 5 Complete: Predictive Modeling")
        return self

if __name__ == "__main__":
    modeler = PredictiveModeler()
    modeler.load_data() \
           .prepare_time_series() \
           .prophet_forecast() \
           .arima_forecast() \
           .capacity_planning_analysis() \
           .generate_forecast_report()
