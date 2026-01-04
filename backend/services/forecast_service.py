"""
Forecast Service - Time series forecasting for payment metrics
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import os

class ForecastService:
    def __init__(self, data_directory: str = None):
        """Initialize forecast service"""
        self.data_directory = data_directory or os.path.join(
            os.path.dirname(__file__), "..", "..", "data", "reports"
        )
    
    def _load_report(self, report_type: str) -> Optional[pd.DataFrame]:
        """Load report data"""
        filepath = os.path.join(self.data_directory, f"{report_type}_report.csv")
        if os.path.exists(filepath):
            return pd.read_csv(filepath)
        return None
    
    def _parse_currency(self, value: str) -> float:
        """Parse currency string to float"""
        if isinstance(value, (int, float)):
            return float(value)
        return float(str(value).replace('$', '').replace(',', ''))
    
    def _simple_forecast(self, values: List[float], periods: int = 7) -> Dict[str, Any]:
        """Simple linear trend forecast"""
        if len(values) < 2:
            return {"error": "Insufficient data for forecasting"}
        
        x = np.arange(len(values))
        y = np.array(values)
        
        # Linear regression
        slope, intercept = np.polyfit(x, y, 1)
        
        # Generate forecast
        forecast_x = np.arange(len(values), len(values) + periods)
        forecast_values = slope * forecast_x + intercept
        
        # Calculate confidence based on historical variance
        residuals = y - (slope * x + intercept)
        std_error = np.std(residuals)
        
        # Upper and lower bounds (95% confidence)
        upper_bound = forecast_values + 1.96 * std_error
        lower_bound = forecast_values - 1.96 * std_error
        
        return {
            "forecast": [round(v, 2) for v in forecast_values],
            "upper_bound": [round(v, 2) for v in upper_bound],
            "lower_bound": [round(max(0, v), 2) for v in lower_bound],
            "trend": "increasing" if slope > 0 else "decreasing",
            "slope": round(slope, 4),
            "std_error": round(std_error, 2)
        }
    
    def _moving_average_forecast(self, values: List[float], window: int = 3, periods: int = 7) -> Dict[str, Any]:
        """Moving average based forecast"""
        if len(values) < window:
            return {"error": f"Insufficient data, need at least {window} data points"}
        
        # Calculate moving average
        ma = pd.Series(values).rolling(window=window).mean().dropna().tolist()
        
        # Use last MA value for simple forecast
        last_ma = ma[-1]
        
        # Calculate trend from MA
        if len(ma) >= 2:
            ma_trend = (ma[-1] - ma[0]) / len(ma)
        else:
            ma_trend = 0
        
        # Generate forecast with trend
        forecast_values = [last_ma + ma_trend * (i + 1) for i in range(periods)]
        
        # Variance-based bounds
        variance = np.var(values)
        std = np.sqrt(variance)
        
        return {
            "forecast": [round(v, 2) for v in forecast_values],
            "upper_bound": [round(v + 1.96 * std, 2) for v in forecast_values],
            "lower_bound": [round(max(0, v - 1.96 * std), 2) for v in forecast_values],
            "moving_average": [round(v, 2) for v in ma],
            "trend_per_period": round(ma_trend, 4)
        }
    
    def forecast_transaction_volume(self, periods: int = 7) -> Dict[str, Any]:
        """Forecast future transaction volumes"""
        auth_df = self._load_report("authorization")
        
        if auth_df is None:
            return {"error": "Authorization report not available"}
        
        # Parse dates and aggregate by day
        auth_df['date'] = pd.to_datetime(auth_df['timestamp']).dt.date
        daily_counts = auth_df.groupby('date').size().tolist()
        
        if len(daily_counts) < 3:
            return {"error": "Insufficient data for forecasting"}
        
        # Get historical dates
        dates = sorted(auth_df['date'].unique())
        
        # Generate forecast dates
        last_date = max(dates)
        forecast_dates = [
            (datetime.strptime(str(last_date), '%Y-%m-%d') + timedelta(days=i+1)).strftime('%Y-%m-%d')
            for i in range(periods)
        ]
        
        # Run forecasts
        linear_forecast = self._simple_forecast(daily_counts, periods)
        ma_forecast = self._moving_average_forecast(daily_counts, window=min(3, len(daily_counts)), periods=periods)
        
        return {
            "metric": "transaction_volume",
            "historical": {
                "dates": [str(d) for d in dates],
                "values": daily_counts
            },
            "forecast": {
                "dates": forecast_dates,
                "linear": linear_forecast,
                "moving_average": ma_forecast
            },
            "summary": {
                "current_daily_average": round(np.mean(daily_counts), 2),
                "predicted_daily_average": round(np.mean(linear_forecast.get("forecast", [])), 2),
                "trend": linear_forecast.get("trend", "unknown")
            }
        }
    
    def forecast_settlement_amounts(self, periods: int = 7) -> Dict[str, Any]:
        """Forecast future settlement amounts"""
        settlement_df = self._load_report("settlement")
        
        if settlement_df is None:
            return {"error": "Settlement report not available"}
        
        # Parse amounts and dates
        settlement_df['gross_num'] = settlement_df['gross_amount'].apply(self._parse_currency)
        settlement_df['date'] = pd.to_datetime(settlement_df['batch_date']).dt.date
        
        # Aggregate by day
        daily_amounts = settlement_df.groupby('date')['gross_num'].sum().tolist()
        dates = sorted(settlement_df['date'].unique())
        
        if len(daily_amounts) < 2:
            return {"error": "Insufficient data for forecasting"}
        
        # Generate forecast dates
        last_date = max(dates)
        forecast_dates = [
            (datetime.strptime(str(last_date), '%Y-%m-%d') + timedelta(days=i+1)).strftime('%Y-%m-%d')
            for i in range(periods)
        ]
        
        # Run forecast
        forecast = self._simple_forecast(daily_amounts, periods)
        
        return {
            "metric": "settlement_amount",
            "historical": {
                "dates": [str(d) for d in dates],
                "values": [round(v, 2) for v in daily_amounts]
            },
            "forecast": {
                "dates": forecast_dates,
                **forecast
            },
            "summary": {
                "current_daily_average": round(np.mean(daily_amounts), 2),
                "predicted_daily_average": round(np.mean(forecast.get("forecast", [])), 2),
                "trend": forecast.get("trend", "unknown"),
                "total_forecasted": round(sum(forecast.get("forecast", [])), 2)
            }
        }
    
    def forecast_fees(self, periods: int = 7) -> Dict[str, Any]:
        """Forecast interchange and scheme fees"""
        settlement_df = self._load_report("settlement")
        
        if settlement_df is None:
            return {"error": "Settlement report not available"}
        
        # Parse fees and dates
        settlement_df['interchange_num'] = settlement_df['interchange_fee'].apply(self._parse_currency)
        settlement_df['scheme_num'] = settlement_df['scheme_fee'].apply(self._parse_currency)
        settlement_df['date'] = pd.to_datetime(settlement_df['batch_date']).dt.date
        
        # Aggregate by day
        daily_interchange = settlement_df.groupby('date')['interchange_num'].sum().tolist()
        daily_scheme = settlement_df.groupby('date')['scheme_num'].sum().tolist()
        dates = sorted(settlement_df['date'].unique())
        
        # Generate forecast dates
        last_date = max(dates)
        forecast_dates = [
            (datetime.strptime(str(last_date), '%Y-%m-%d') + timedelta(days=i+1)).strftime('%Y-%m-%d')
            for i in range(periods)
        ]
        
        # Run forecasts
        interchange_forecast = self._simple_forecast(daily_interchange, periods)
        scheme_forecast = self._simple_forecast(daily_scheme, periods)
        
        return {
            "metric": "fees",
            "historical": {
                "dates": [str(d) for d in dates],
                "interchange": [round(v, 2) for v in daily_interchange],
                "scheme": [round(v, 2) for v in daily_scheme]
            },
            "forecast": {
                "dates": forecast_dates,
                "interchange": interchange_forecast,
                "scheme": scheme_forecast
            },
            "summary": {
                "total_interchange_forecast": round(sum(interchange_forecast.get("forecast", [])), 2),
                "total_scheme_forecast": round(sum(scheme_forecast.get("forecast", [])), 2),
                "interchange_trend": interchange_forecast.get("trend", "unknown"),
                "scheme_trend": scheme_forecast.get("trend", "unknown")
            }
        }
    
    def detect_anomalies(self, report_type: str = "authorization") -> Dict[str, Any]:
        """Detect anomalies in transaction patterns"""
        df = self._load_report(report_type)
        
        if df is None:
            return {"error": f"Report type '{report_type}' not available"}
        
        anomalies = []
        
        # For authorization reports
        if report_type == "authorization":
            df['amount_num'] = df['amount'].apply(self._parse_currency)
            
            # High-value transaction anomalies (> 2 std from mean)
            mean_amount = df['amount_num'].mean()
            std_amount = df['amount_num'].std()
            threshold = mean_amount + 2 * std_amount
            
            high_value = df[df['amount_num'] > threshold]
            for _, row in high_value.iterrows():
                anomalies.append({
                    "type": "high_value_transaction",
                    "transaction_id": row.get('transaction_id', 'Unknown'),
                    "amount": row['amount_num'],
                    "threshold": round(threshold, 2),
                    "merchant": row.get('merchant_name', 'Unknown'),
                    "severity": "warning"
                })
            
            # High decline rate merchants
            merchant_stats = df.groupby('merchant_name').apply(
                lambda x: (x['response_code'] != '00').sum() / len(x)
            )
            high_decline = merchant_stats[merchant_stats > 0.2]  # > 20% decline rate
            
            for merchant, rate in high_decline.items():
                anomalies.append({
                    "type": "high_decline_rate",
                    "merchant": merchant,
                    "decline_rate": round(rate * 100, 2),
                    "severity": "alert" if rate > 0.3 else "warning"
                })
        
        return {
            "report_type": report_type,
            "anomaly_count": len(anomalies),
            "anomalies": anomalies,
            "analysis_timestamp": datetime.now().isoformat()
        }
