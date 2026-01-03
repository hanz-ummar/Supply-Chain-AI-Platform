"""
Supply Chain AI Platform - Statistical Utilities
=================================================
Lightweight statistical analysis functions to complement LLM agents.

Provides:
- Z-score anomaly detection
- Moving averages and trend detection
- Correlation analysis
- Basic statistical summaries
- Prophet time-series forecasting (optional)
"""

import numpy as np
import pandas as pd
from typing import Any
from scipy import stats as scipy_stats

# Prophet is optional - forecasting will be skipped if not installed
try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except ImportError:
    PROPHET_AVAILABLE = False
    Prophet = None

from src.utils.helpers import logger



class StatisticalAnalyzer:
    """
    Statistical analysis utilities for supply chain data.
    Provides quantitative backing for LLM agent insights.
    """
    
    def __init__(self, df: pd.DataFrame):
        """
        Initialize analyzer with DataFrame.
        
        Args:
            df: Supply chain data DataFrame
        """
        self.df = df
        logger.debug(f"StatisticalAnalyzer initialized with {len(df)} rows")
    
    # =========================================================================
    # ANOMALY DETECTION
    # =========================================================================
    
    def detect_anomalies_zscore(
        self, 
        column: str, 
        threshold: float = 2.0,
        group_by: str = None
    ) -> pd.DataFrame:
        """
        Detect anomalies using Z-score method.
        
        Args:
            column: Numeric column to analyze
            threshold: Z-score threshold (default 2.0 = ~95% confidence)
            group_by: Optional column to group by before calculating
            
        Returns:
            DataFrame with anomaly flags and z-scores
        """
        if column not in self.df.columns:
            logger.warning(f"Column '{column}' not found")
            return pd.DataFrame()
        
        result_df = self.df.copy()
        
        if group_by and group_by in self.df.columns:
            # Calculate Z-scores within groups
            result_df[f'{column}_zscore'] = result_df.groupby(group_by)[column].transform(
                lambda x: (x - x.mean()) / x.std() if x.std() > 0 else 0
            )
        else:
            # Global Z-score
            mean = self.df[column].mean()
            std = self.df[column].std()
            if std > 0:
                result_df[f'{column}_zscore'] = (self.df[column] - mean) / std
            else:
                result_df[f'{column}_zscore'] = 0
        
        # Flag anomalies
        result_df[f'{column}_is_anomaly'] = abs(result_df[f'{column}_zscore']) > threshold
        
        # Get anomalies only
        anomalies = result_df[result_df[f'{column}_is_anomaly']]
        
        logger.info(f"Z-score analysis on '{column}': {len(anomalies)} anomalies detected (threshold={threshold})")
        
        return result_df
    
    def get_anomaly_summary(self, columns: list[str], threshold: float = 2.0) -> dict[str, Any]:
        """
        Get summary of anomalies across multiple columns.
        
        Args:
            columns: List of numeric columns to analyze
            threshold: Z-score threshold
            
        Returns:
            Summary dict with anomaly counts and details
        """
        summary = {
            "threshold": threshold,
            "columns_analyzed": [],
            "total_anomalies": 0,
            "anomalies_by_column": {},
            "high_risk_items": []
        }
        
        for col in columns:
            if col not in self.df.columns:
                continue
                
            result = self.detect_anomalies_zscore(col, threshold)
            anomaly_count = result[f'{col}_is_anomaly'].sum()
            
            summary["columns_analyzed"].append(col)
            summary["anomalies_by_column"][col] = int(anomaly_count)
            summary["total_anomalies"] += anomaly_count
            
            # Get top anomalies for this column
            anomalies = result[result[f'{col}_is_anomaly']].nlargest(5, f'{col}_zscore')
            if len(anomalies) > 0:
                summary["high_risk_items"].extend(
                    anomalies[['sku', col, f'{col}_zscore']].to_dict('records')[:3]
                )
        
        return summary
    
    # =========================================================================
    # TREND ANALYSIS
    # =========================================================================
    
    def calculate_moving_average(
        self, 
        column: str, 
        window: int = 7,
        group_by: str = None
    ) -> pd.DataFrame:
        """
        Calculate moving average for trend detection.
        
        Args:
            column: Numeric column to analyze
            window: Window size for moving average
            group_by: Optional column to group by
            
        Returns:
            DataFrame with moving average column added
        """
        if column not in self.df.columns:
            return self.df
        
        result_df = self.df.copy()
        
        if group_by and group_by in self.df.columns:
            result_df[f'{column}_ma{window}'] = result_df.groupby(group_by)[column].transform(
                lambda x: x.rolling(window=min(window, len(x)), min_periods=1).mean()
            )
        else:
            result_df[f'{column}_ma{window}'] = self.df[column].rolling(
                window=window, min_periods=1
            ).mean()
        
        return result_df
    
    def detect_trends(self, column: str, group_by: str = None) -> dict[str, Any]:
        """
        Detect trends (increasing/decreasing) in data.
        
        Args:
            column: Numeric column to analyze
            group_by: Optional column to group by
            
        Returns:
            Trend analysis results
        """
        if column not in self.df.columns:
            return {"error": f"Column '{column}' not found"}
        
        if group_by and group_by in self.df.columns:
            trends = {}
            for group_name, group_df in self.df.groupby(group_by):
                if len(group_df) >= 3:
                    values = group_df[column].values
                    # Calculate trend using linear regression slope
                    x = np.arange(len(values))
                    slope, _, r_value, _, _ = scipy_stats.linregress(x, values)
                    
                    trend = "increasing" if slope > 0 else "decreasing" if slope < 0 else "stable"
                    strength = abs(r_value)
                    
                    trends[str(group_name)] = {
                        "trend": trend,
                        "slope": round(slope, 4),
                        "strength": round(strength, 4),
                        "mean": round(group_df[column].mean(), 2)
                    }
            return {"column": column, "group_by": group_by, "trends": trends}
        else:
            values = self.df[column].values
            if len(values) >= 3:
                x = np.arange(len(values))
                slope, _, r_value, _, _ = scipy_stats.linregress(x, values)
                trend = "increasing" if slope > 0.01 else "decreasing" if slope < -0.01 else "stable"
                return {
                    "column": column,
                    "trend": trend,
                    "slope": round(slope, 4),
                    "strength": round(abs(r_value), 4)
                }
        
        return {"column": column, "trend": "insufficient_data"}
    
    # =========================================================================
    # CORRELATION ANALYSIS
    # =========================================================================
    
    def calculate_correlations(self, columns: list[str] = None) -> pd.DataFrame:
        """
        Calculate correlation matrix for numeric columns.
        
        Args:
            columns: Specific columns to analyze (default: all numeric)
            
        Returns:
            Correlation matrix as DataFrame
        """
        numeric_df = self.df.select_dtypes(include=[np.number])
        
        if columns:
            columns = [c for c in columns if c in numeric_df.columns]
            numeric_df = numeric_df[columns]
        
        corr_matrix = numeric_df.corr()
        return corr_matrix
    
    def find_strong_correlations(
        self, 
        threshold: float = 0.7,
        columns: list[str] = None
    ) -> list[dict[str, Any]]:
        """
        Find pairs of columns with strong correlations.
        
        Args:
            threshold: Correlation threshold (0.7 = strong)
            columns: Specific columns to analyze
            
        Returns:
            List of correlation pairs
        """
        corr_matrix = self.calculate_correlations(columns)
        
        strong_correlations = []
        
        for i, col1 in enumerate(corr_matrix.columns):
            for j, col2 in enumerate(corr_matrix.columns):
                if i < j:  # Upper triangle only (avoid duplicates)
                    corr_value = corr_matrix.loc[col1, col2]
                    if abs(corr_value) >= threshold:
                        strong_correlations.append({
                            "column1": col1,
                            "column2": col2,
                            "correlation": round(corr_value, 4),
                            "relationship": "positive" if corr_value > 0 else "negative",
                            "strength": "strong" if abs(corr_value) >= 0.8 else "moderate"
                        })
        
        # Sort by absolute correlation
        strong_correlations.sort(key=lambda x: abs(x['correlation']), reverse=True)
        
        logger.info(f"Found {len(strong_correlations)} strong correlations (threshold={threshold})")
        return strong_correlations
    
    # =========================================================================
    # STATISTICAL SUMMARIES
    # =========================================================================
    
    def get_column_stats(self, column: str) -> dict[str, Any]:
        """Get comprehensive statistics for a numeric column."""
        if column not in self.df.columns:
            return {"error": f"Column '{column}' not found"}
        
        data = self.df[column].dropna()
        
        if len(data) == 0:
            return {"error": "No valid data"}
        
        return {
            "column": column,
            "count": int(len(data)),
            "mean": round(float(data.mean()), 4),
            "median": round(float(data.median()), 4),
            "std": round(float(data.std()), 4),
            "min": round(float(data.min()), 4),
            "max": round(float(data.max()), 4),
            "q25": round(float(data.quantile(0.25)), 4),
            "q75": round(float(data.quantile(0.75)), 4),
            "iqr": round(float(data.quantile(0.75) - data.quantile(0.25)), 4),
            "skewness": round(float(data.skew()), 4),
            "kurtosis": round(float(data.kurtosis()), 4),
        }
    
    def get_grouped_stats(
        self, 
        value_column: str, 
        group_column: str,
        agg_funcs: list[str] = None
    ) -> pd.DataFrame:
        """
        Get statistics grouped by a categorical column.
        
        Args:
            value_column: Numeric column to aggregate
            group_column: Column to group by
            agg_funcs: Aggregation functions (default: mean, sum, count, std)
            
        Returns:
            DataFrame with grouped statistics
        """
        if value_column not in self.df.columns or group_column not in self.df.columns:
            return pd.DataFrame()
        
        if agg_funcs is None:
            agg_funcs = ['mean', 'sum', 'count', 'std', 'min', 'max']
        
        grouped = self.df.groupby(group_column)[value_column].agg(agg_funcs)
        grouped = grouped.round(2)
        
        return grouped.sort_values('mean', ascending=False)
    
    # =========================================================================
    # RISK SCORING
    # =========================================================================
    
    def calculate_risk_score(
        self,
        risk_columns: list[str],
        weights: dict[str, float] = None
    ) -> pd.DataFrame:
        """
        Calculate composite risk score based on multiple factors.
        
        Args:
            risk_columns: Columns contributing to risk
            weights: Optional weights for each column
            
        Returns:
            DataFrame with risk scores
        """
        result_df = self.df.copy()
        
        if weights is None:
            weights = {col: 1.0 for col in risk_columns}
        
        # Normalize each column and calculate weighted sum
        risk_scores = pd.Series(0.0, index=self.df.index)
        total_weight = 0
        
        for col in risk_columns:
            if col in self.df.columns:
                # Min-max normalization
                col_data = self.df[col]
                min_val = col_data.min()
                max_val = col_data.max()
                
                if max_val > min_val:
                    normalized = (col_data - min_val) / (max_val - min_val)
                else:
                    normalized = 0
                
                weight = weights.get(col, 1.0)
                risk_scores += normalized * weight
                total_weight += weight
        
        if total_weight > 0:
            result_df['risk_score'] = (risk_scores / total_weight * 100).round(2)
        else:
            result_df['risk_score'] = 0
        
        # Categorize risk
        result_df['risk_category'] = pd.cut(
            result_df['risk_score'],
            bins=[0, 25, 50, 75, 100],
            labels=['Low', 'Medium', 'High', 'Critical']
        )
        
        logger.info(f"Calculated risk scores: mean={result_df['risk_score'].mean():.2f}")
        
        return result_df


class TimeSeriesForecaster:
    """
    Advanced time-series forecasting using Facebook Prophet.
    Provides demand prediction and trend analysis.
    """
    
    def __init__(self, df: pd.DataFrame):
        """
        Initialize forecaster with DataFrame.
        
        Args:
            df: Supply chain data DataFrame
        """
        self.df = df.copy()
        if 'order_date' in self.df.columns:
            self.df['order_date'] = pd.to_datetime(self.df['order_date'])
        logger.debug(f"TimeSeriesForecaster initialized with {len(df)} rows")

    def forecast_demand(
        self, 
        target_col: str = "number_of_products_sold",
        periods: int = 30,
        freq: str = 'D',
        group_by: str = None,
        group_value: str = None
    ) -> dict[str, Any]:
        """
        Forecast demand using Prophet.
        
        Args:
            target_col: Column to forecast
            periods: Number of periods to forecast
            freq: Frequency ('D' for daily, 'W' for weekly)
            group_by: Filter data by this column
            group_value: Value to filter for
            
        Returns:
            Dict with forecast results and metrics
        """
        try:
            # Prepare data for Prophet
            df_prophet = self.df.copy()
            
            if group_by and group_value:
                df_prophet = df_prophet[df_prophet[group_by] == group_value]
            
            if len(df_prophet) < 2:
                return {"error": "Insufficient data for forecasting"}
            
            # Aggregate by date
            df_prophet = df_prophet.groupby('order_date')[target_col].sum().reset_index()
            df_prophet.columns = ['ds', 'y']
            
            # Initialize and fit model
            model = Prophet(
                yearly_seasonality=True,
                weekly_seasonality=True,
                daily_seasonality=False,
                interval_width=0.95
            )
            model.fit(df_prophet)
            
            # Create future dataframe
            future = model.make_future_dataframe(periods=periods, freq=freq)
            forecast = model.predict(future)
            
            # Extract results
            last_actual = df_prophet['y'].iloc[-1]
            forecasted_values = forecast.tail(periods)
            mean_forecast = forecasted_values['yhat'].mean()
            
            # Calculate trend based on forecast vs recent history
            recent_avg = df_prophet['y'].tail(7).mean()
            trend_direction = "increasing" if mean_forecast > recent_avg else "decreasing"
            
            return {
                "success": True,
                "target": target_col,
                "group": f"{group_by}={group_value}" if group_by else "Global",
                "periods": periods,
                "last_actual": round(float(last_actual), 2),
                "mean_forecast": round(float(mean_forecast), 2),
                "trend": trend_direction,
                "forecast_data": forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(periods).to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"Prophet forecasting failed: {e}")
            return {"success": False, "error": str(e)}


# Convenience functions
def analyze_anomalies(df: pd.DataFrame, column: str, threshold: float = 2.0) -> dict:
    """Quick anomaly detection for a column."""
    analyzer = StatisticalAnalyzer(df)
    result = analyzer.detect_anomalies_zscore(column, threshold)
    anomaly_count = result[f'{column}_is_anomaly'].sum()
    return {
        "column": column,
        "threshold": threshold,
        "total_rows": len(df),
        "anomalies_found": int(anomaly_count),
        "anomaly_percentage": round(anomaly_count / len(df) * 100, 2)
    }


def find_correlations(df: pd.DataFrame, threshold: float = 0.7) -> list[dict]:
    """Quick correlation finder."""
    analyzer = StatisticalAnalyzer(df)
    return analyzer.find_strong_correlations(threshold)


def get_risk_analysis(df: pd.DataFrame) -> dict:
    """
    Comprehensive risk analysis for supply chain data.
    
    Returns summary of risk factors.
    """
    analyzer = StatisticalAnalyzer(df)
    
    # Analyze key risk indicators
    risk_columns = ['defect_rates', 'lead_times', 'shipping_costs']
    available_columns = [c for c in risk_columns if c in df.columns]
    
    result = {
        "anomalies": {},
        "correlations": [],
        "high_risk_suppliers": [],
        "statistics": {}
    }
    
    # Anomaly detection
    for col in available_columns:
        anomaly_result = analyze_anomalies(df, col)
        result["anomalies"][col] = anomaly_result
    
    # Correlations
    result["correlations"] = analyzer.find_strong_correlations(0.5, available_columns)
    
    # Supplier risk
    if 'supplier_name' in df.columns and 'defect_rates' in df.columns:
        supplier_stats = analyzer.get_grouped_stats('defect_rates', 'supplier_name')
        if len(supplier_stats) > 0:
            high_risk = supplier_stats.head(5).to_dict()
            result["high_risk_suppliers"] = list(supplier_stats.head(5).index)
    
    # Basic statistics
    for col in available_columns:
        result["statistics"][col] = analyzer.get_column_stats(col)
    
    return result
