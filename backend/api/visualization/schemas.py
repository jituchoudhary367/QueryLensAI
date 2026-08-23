from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

class VisualSpec(BaseModel):
    type: str = Field(..., description="line_chart, bar_chart, pie_chart, area_chart, table, kpi_card")
    title: str
    metric: str
    dimension: Optional[str] = None

class DashboardSpec(BaseModel):
    dashboard_title: str
    kpis: List[str]
    visuals: List[VisualSpec]
    filters: Optional[List[str]] = []

class PlanRequest(BaseModel):
    connection_id: int
    request: str

class PlanResponse(BaseModel):
    id: int
    connection_id: int
    request_text: str
    spec_json: DashboardSpec
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True
