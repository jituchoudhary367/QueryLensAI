from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class ConnectionBase(BaseModel):
    name: str
    engine: str
    host: Optional[str] = None
    port: Optional[int] = None
    database: str
    username: Optional[str] = None

class ConnectionCreate(ConnectionBase):
    password: Optional[str] = None

class ConnectionUpdate(BaseModel):
    name: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    database: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None

class ConnectionResponse(ConnectionBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
