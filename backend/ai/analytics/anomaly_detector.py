import pandas as pd
from typing import List, Dict, Any

class AnomalyDetector:
    def detect_anomalies(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Uses IQR (Interquartile Range) to detect statistical anomalies in numeric columns.
        Returns a list of anomalies found.
        """
        anomalies = []
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                
                if IQR == 0:
                    continue
                    
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
                
                if not outliers.empty:
                    for index, row in outliers.iterrows():
                        anomalies.append({
                            "column": col,
                            "value": float(row[col]),
                            "reason": f"Value {row[col]} falls outside expected range [{lower_bound:.2f}, {upper_bound:.2f}]",
                            "row_index": index
                        })
        return anomalies
