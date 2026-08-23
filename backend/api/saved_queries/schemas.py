from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class SavedQueryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    connection_id: int
    question: Optional[str] = None
    sql_query: str

class SavedQueryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    sql_query: Optional[str] = None

class SavedQueryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    connection_id: int
    question: Optional[str]
    sql_query: str
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True
