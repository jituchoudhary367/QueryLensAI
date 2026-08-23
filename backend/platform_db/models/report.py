from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from ..database import Base

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(Text, nullable=True)
    connection_id = Column(Integer, ForeignKey("connections.id"), nullable=False)
    question = Column(Text, nullable=True)
    sql_query = Column(Text, nullable=False)
    
    # Store the JSON snapshot of the insights and profile
    analysis_snapshot = Column(JSON, nullable=True) 
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
