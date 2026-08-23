import pandas as pd
from typing import List, Dict, Any

class DataProfiler:
    def __init__(self):
        pass

    def profile_results(self, rows: List[Dict[str, Any]], columns: List[str]) -> Dict[str, Any]:
        """
        Profiles query results, returning row count, null analysis, min/max, 
        and basic distributions for numeric columns.
        """
        if not rows:
            return {"row_count": 0, "columns": {}}
            
        df = pd.DataFrame(rows, columns=columns)
        
        profile = {
            "row_count": len(df),
            "columns": {}
        }
        
        for col in columns:
            col_data = df[col]
            col_profile = {
                "null_count": int(col_data.isnull().sum()),
                "type": str(col_data.dtype)
            }
            
            if pd.api.types.is_numeric_dtype(col_data):
                col_profile["min"] = float(col_data.min()) if not pd.isna(col_data.min()) else None
                col_profile["max"] = float(col_data.max()) if not pd.isna(col_data.max()) else None
                col_profile["mean"] = float(col_data.mean()) if not pd.isna(col_data.mean()) else None
                # Outlier detection via IQR
                Q1 = col_data.quantile(0.25)
                Q3 = col_data.quantile(0.75)
                IQR = Q3 - Q1
                outliers = col_data[(col_data < (Q1 - 1.5 * IQR)) | (col_data > (Q3 + 1.5 * IQR))]
                col_profile["outliers_count"] = len(outliers)
            
            elif pd.api.types.is_datetime64_any_dtype(col_data):
                col_profile["min_date"] = str(col_data.min()) if not pd.isna(col_data.min()) else None
                col_profile["max_date"] = str(col_data.max()) if not pd.isna(col_data.max()) else None
            
            else:
                # Categorical or text
                col_profile["unique_count"] = int(col_data.nunique())
                if col_profile["unique_count"] < 10:
                    col_profile["top_values"] = col_data.value_counts().head(5).to_dict()
                    
            profile["columns"][col] = col_profile
            
        return profile
