from fastapi import APIRouter
import pandas as pd
from . import schemas
from ...ai.analytics.profiler import DataProfiler
from ...ai.analytics.anomaly_detector import AnomalyDetector
from ...ai.analytics.trend_detector import TrendDetector
from ...ai.analytics.insight_generator import InsightGenerator

router = APIRouter()

@router.post("/generate", response_model=schemas.AnalysisResponse)
def generate_analysis(req: schemas.AnalyzeRequest):
    # 1. Profile data
    profiler = DataProfiler()
    profile = profiler.profile_results(req.rows, req.columns)
    
    # 2. Extract heuristics (Anomalies & Trends)
    df = pd.DataFrame(req.rows, columns=req.columns) if req.rows else pd.DataFrame()
    
    anomalies = []
    trends = []
    if not df.empty:
        anomaly_detector = AnomalyDetector()
        anomalies = anomaly_detector.detect_anomalies(df)
        
        trend_detector = TrendDetector()
        trends = trend_detector.detect_trends(df)
    
    # 3. Generate Insights (LLM)
    insight_gen = InsightGenerator()
    insights = insight_gen.generate_insights(req.question, req.sql, profile)
    
    # Merge heuristics into observations if not already present
    observations = insights.get("observations", [])
    for anomaly in anomalies:
        obs_text = f"Anomaly detected in '{anomaly['column']}': {anomaly['reason']}"
        if obs_text not in observations:
            observations.append(obs_text)
            
    for trend in trends:
        obs_text = f"Trend in '{trend['metric']}': {trend['description']} ({trend['percentage']})"
        if obs_text not in observations:
            observations.append(obs_text)
            
    return schemas.AnalysisResponse(
        summary=insights.get("summary", "Analysis complete."),
        metrics=insights.get("metrics", []),
        observations=observations,
        anomalies=anomalies,
        trends=trends
    )
