from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class AnalyzeRequest(BaseModel):
    question: str
    sql: str
    rows: List[Dict[str, Any]]
    columns: List[str]

class MetricCard(BaseModel):
    name: str
    value: str
    trend: Optional[str] = None
    trend_percentage: Optional[str] = None

class AnalysisResponse(BaseModel):
    summary: str
    metrics: List[MetricCard]
    observations: List[str]
    anomalies: List[Dict[str, Any]]
    trends: List[Dict[str, Any]]
