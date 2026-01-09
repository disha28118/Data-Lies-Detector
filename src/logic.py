import pandas as pd
import numpy as np
from scipy.stats import linregress

class KPITrustEngine:
    def __init__(self, df):
        # Expects columns: ['Date', 'Segment', 'Target_Metric']
        self.df = df.copy()
        self.df['Date'] = pd.to_datetime(self.df['Date'])
        self.df['Month'] = self.df['Date'].dt.to_period('M')

    def calculate_trend_slope(self, series):
        """Returns the slope of the linear regression line."""
        if len(series) < 2: return 0
        
        # --- CRITICAL FIX: SAFETY CHECK ---
        # If the data is not numbers (e.g., Dates or Text), return 0 to prevent crash.
        if not pd.api.types.is_numeric_dtype(series):
            return 0
            
        y = series.values
        x = np.arange(len(y))
        
        try:
            slope, _, _, _, _ = linregress(x, y)
            return slope
        except Exception:
            return 0

    def detect_simpsons_paradox(self, metric_col, agg_func='mean'):
        """
        Detects if Global Trend moves opposite to Segment Trends.
        """
        # 1. Global Trend
        # Ensure we only aggregate numeric data
        try:
            monthly_global = self.df.groupby('Month')[metric_col].agg(agg_func)
        except Exception:
            # Fallback if aggregation fails
            return False, ["Error: Could not aggregate data. Check if metric is numeric."], 0

        global_slope = self.calculate_trend_slope(monthly_global)
        
        # 2. Segment Trends
        segments = self.df['Segment'].unique()
        segment_slopes = []
        
        for seg in segments:
            seg_data = self.df[self.df['Segment'] == seg]
            if len(seg_data) > 1:
                monthly_seg = seg_data.groupby('Month')[metric_col].agg(agg_func)
                segment_slopes.append(self.calculate_trend_slope(monthly_seg))
            
        # 3. Detection Logic
        has_paradox = False
        details = []
        
        # Check: If global is UP, but most segments are DOWN
        if global_slope > 0 and len([s for s in segment_slopes if s < 0]) > (len(segments) / 2):
            has_paradox = True
            details.append("Global trend is Positive, but majority of segments are Negative.")
            
        # Check: If global is UP, but the largest segment is CRASHING
        elif global_slope > 0 and any(s < -0.5 for s in segment_slopes):
             has_paradox = True
             details.append("Global trend is masking a crash in a key segment.")

        return has_paradox, details, global_slope

    def analyze_kpi(self, original_name, col_name, kpi_type="avg"):
        score = 100
        penalties = []
        
        # A. Vanity Check
        if "cumulative" in original_name.lower() or "total" in original_name.lower():
            # Simple heuristic: if variance is low and slope always positive
            try:
                monthly = self.df.groupby('Month')[col_name].sum()
                if (monthly.diff().dropna() >= 0).all():
                    score -= 30
                    penalties.append("Vanity Risk: Metric appears to be cumulative (always increases).")
            except:
                pass
        
        # B. Simpson's Paradox
        agg = 'mean' if kpi_type == 'avg' else 'sum'
        paradox, p_details, trend = self.detect_simpsons_paradox(col_name, agg)
        
        if paradox:
            score -= 50
            penalties.extend(p_details)
            
        # C. Volatility Check
        try:
            monthly = self.df.groupby('Month')[col_name].agg(agg)
            volatility = monthly.pct_change().std()
            if volatility > 0.3:
                score -= 15
                penalties.append(f"High Volatility detected (Std Dev: {volatility:.2f}).")
        except:
            pass

        score = max(0, score)
        
        status = "Trustworthy"
        if score < 50: status = "CRITICAL"
        elif score < 80: status = "CAUTION"
        
        return {
            "KPI": original_name,
            "Score": score,
            "Status": status,
            "Penalties": penalties,
            "Global_Trend": trend
        }