import pandas as pd
from typing import List, Dict, Any

class TrendDetector:
    def detect_trends(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Identifies directional trends when a time dimension is present.
        """
        trends = []
        
        # 1. Identify time dimension
        time_cols = [col for col in df.columns if pd.api.types.is_datetime64_any_dtype(df[col]) or 'date' in col.lower() or 'time' in col.lower() or 'month' in col.lower() or 'year' in col.lower()]
        
        if not time_cols:
            return trends
            
        time_col = time_cols[0]
        
        # Sort by time
        try:
            df_sorted = df.sort_values(by=time_col)
        except Exception:
            return trends # Can't sort, abort
            
        # 2. Look for numeric columns to find trends
        for col in df.columns:
            if col != time_col and pd.api.types.is_numeric_dtype(df[col]):
                series = df_sorted[col].dropna()
                if len(series) < 3:
                    continue
                
                first_val = series.iloc[0]
                last_val = series.iloc[-1]
                
                if first_val == 0:
                    continue
                    
                pct_change = ((last_val - first_val) / abs(first_val)) * 100
                
                if pct_change > 5:
                    trends.append({
                        "metric": col,
                        "trend": "up",
                        "percentage": f"+{pct_change:.1f}%",
                        "description": f"{col} has generally increased over the period."
                    })
                elif pct_change < -5:
                    trends.append({
                        "metric": col,
                        "trend": "down",
                        "percentage": f"{pct_change:.1f}%",
                        "description": f"{col} has generally decreased over the period."
                    })
                    
        return trends
