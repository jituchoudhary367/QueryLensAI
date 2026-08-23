from pydantic import BaseModel
from typing import List

class PermissionUpdate(BaseModel):
    table_name: str
    column_name: str = None # None means table-level permission
    is_queryable: bool

class PermissionUpdateBatch(BaseModel):
    connection_id: int
    updates: List[PermissionUpdate]

class PermissionResponse(BaseModel):
    connection_id: int
    table_name: str
    column_name: str = None
    is_queryable: bool

    class Config:
        from_attributes = True
