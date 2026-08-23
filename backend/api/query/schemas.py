from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class QueryRequest(BaseModel):
    connection_id: int
    question: str
    previous_question: Optional[str] = None
    previous_sql: Optional[str] = None
    channel_id: Optional[str] = None

class QueryResponse(BaseModel):
    sql: str
    columns: Optional[List[str]] = []
    rows: Optional[List[Dict[str, Any]]] = []
    row_count: Optional[int] = 0
    execution_time_ms: Optional[float] = 0.0
    task_id: Optional[str] = None
    status: Optional[str] = "completed"
