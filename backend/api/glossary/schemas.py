from pydantic import BaseModel
from datetime import datetime

class GlossaryTermCreate(BaseModel):
    connection_id: int
    term: str
    definition: str

class GlossaryTermResponse(BaseModel):
    id: int
    connection_id: int
    term: str
    definition: str
    created_at: datetime
    
    class Config:
        from_attributes = True
