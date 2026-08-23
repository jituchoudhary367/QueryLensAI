from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..deps import get_db
from ...platform_db.models.connection import Connection
from ...platform_db.models.audit_log import AuditLog
from ..connections.router import get_connector
from ...ai.text_to_sql.sql_validator import SQLValidator
from ...db.query_executor import QueryExecutor
from .schemas import QueryResponse

router = APIRouter()

class ManualQueryRequest(BaseModel):
    connection_id: int
    sql: str

def log_audit(db: Session, connection_id: int, action: str, sql: str, status: str, error_message: str = None, execution_time_ms: float = None):
    audit_entry = AuditLog(
        connection_id=connection_id,
        action=action,
        sql_query=sql,
        status=status,
        error_message=error_message,
        execution_time_ms=execution_time_ms
    )
    db.add(audit_entry)
    db.commit()

@router.post("/execute", response_model=QueryResponse)
def execute_manual_query(req: ManualQueryRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Executes a manually edited SQL query. It still passes through the same AST validation layer.
    """
    conn = db.query(Connection).filter(Connection.id == req.connection_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
        
    try:
        # 1. Validate AST 
        validator = SQLValidator(conn.engine)
        safe_sql = validator.validate_and_format(req.sql)
        
        # 2. Execute
        connector = get_connector(conn)
        executor = QueryExecutor(connector)
        result = executor.execute(safe_sql)
        
        # Log success asynchronously
        background_tasks.add_task(
            log_audit, 
            db=Session(db.get_bind()), 
            connection_id=conn.id, 
            action="manual_edit", 
            sql=safe_sql, 
            status="success", 
            execution_time_ms=result["execution_time_ms"]
        )
        
        return QueryResponse(
            sql=safe_sql,
            columns=result["columns"],
            rows=result["rows"],
            row_count=result["row_count"],
            execution_time_ms=result["execution_time_ms"]
        )
    except Exception as e:
        # Log error asynchronously
        background_tasks.add_task(
            log_audit, 
            db=Session(db.get_bind()), 
            connection_id=conn.id, 
            action="manual_edit", 
            sql=req.sql, 
            status="error", 
            error_message=str(e)
        )
        raise HTTPException(status_code=400, detail=str(e))
