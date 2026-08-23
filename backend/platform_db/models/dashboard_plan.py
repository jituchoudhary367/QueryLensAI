from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from ..database import Base

class DashboardPlan(Base):
    __tablename__ = "dashboard_plans"

    id = Column(Integer, primary_key=True, index=True)
    connection_id = Column(Integer, ForeignKey("connections.id"), nullable=False)
    request_text = Column(Text, nullable=False)
    
    # Stores the JSON representation of the dashboard spec (title, kpis, visuals, filters)
    spec_json = Column(JSON, nullable=False)
    
    status = Column(String, default="pending_approval") # "pending_approval", "approved", "deployed", "failed"
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
