from pydantic import BaseModel
from typing import List, Optional

class ColumnSchema(BaseModel):
    name: str
    type: str
    primary_key: bool
    nullable: bool

class TableSchema(BaseModel):
    table_name: str
    columns: List[ColumnSchema]
    
class SchemaExtractionResponse(BaseModel):
    status: str
    tables_extracted: int
