from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from . import schemas
from ..deps import get_db
from ...platform_db.models.connection import Connection
from ..connections.router import get_connector
from ...ai.text_to_sql.schema_retriever import SchemaRetriever
from ...ai.text_to_sql.sql_repair import SQLRepairLoop
from ...db.query_executor import QueryExecutor

router = APIRouter()

@router.post("/", response_model=schemas.QueryResponse)
def execute_nl_query(req: schemas.QueryRequest, db: Session = Depends(get_db)):
    conn = db.query(Connection).filter(Connection.id == req.connection_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
        
    try:
        # 1. Retrieve schema
        retriever = SchemaRetriever(db, req.connection_id)
        relevant_schema = retriever.retrieve_relevant_schema(req.question)
        
        # 2. Text-to-SQL + AST Validation via Repair Loop
        repair_loop = SQLRepairLoop(conn.engine)
        safe_sql = repair_loop.generate_and_validate(req.question, relevant_schema)
        
        # 3. Execute
        connector = get_connector(conn)
        executor = QueryExecutor(connector)
        result = executor.execute(safe_sql)
        
        return schemas.QueryResponse(
            sql=safe_sql,
            columns=result["columns"],
            rows=result["rows"],
            row_count=result["row_count"],
            execution_time_ms=result["execution_time_ms"]
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
