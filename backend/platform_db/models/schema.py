from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
from ..database import Base

class TableMetadata(Base):
    __tablename__ = "table_metadata"

    id = Column(Integer, primary_key=True, index=True)
    connection_id = Column(Integer, ForeignKey("connections.id", ondelete="CASCADE"), nullable=False)
    table_name = Column(String, nullable=False)
    description = Column(String, nullable=True) # LLM generated summary
    
    # Store the schema embedding (e.g. 1536 dims for OpenAI ada-002)
    embedding = Column(Vector(1536))
    
    columns = relationship("ColumnMetadata", back_populates="table", cascade="all, delete-orphan")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ColumnMetadata(Base):
    __tablename__ = "column_metadata"

    id = Column(Integer, primary_key=True, index=True)
    table_id = Column(Integer, ForeignKey("table_metadata.id", ondelete="CASCADE"), nullable=False)
    column_name = Column(String, nullable=False)
    data_type = Column(String, nullable=False)
    description = Column(String, nullable=True)
    is_primary_key = Column(Integer, default=0)
    
    table = relationship("TableMetadata", back_populates="columns")
