from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.sql import func
from ..database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    connection_id = Column(Integer, ForeignKey("connections.id"), nullable=False)
    user_id = Column(String, default="anonymous") # Placeholder for auth
    action = Column(String, nullable=False) # e.g. "execute_query", "manual_edit"
    sql_query = Column(Text, nullable=False)
    execution_time_ms = Column(Float, nullable=True)
    status = Column(String, nullable=False) # "success", "error"
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
