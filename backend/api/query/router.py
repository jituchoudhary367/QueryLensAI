from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session

from . import schemas
from ..deps import get_db
from ...platform_db.models.connection import Connection
from ..connections.router import get_connector
from ...ai.text_to_sql.schema_retriever import SchemaRetriever
from ...ai.text_to_sql.sql_repair import SQLRepairLoop
from ...db.query_executor import QueryExecutor
from .editor import router as editor_router, log_audit

router = APIRouter()
router.include_router(editor_router, prefix="/editor", tags=["editor"])

from fastapi import Header
import json

@router.post("/", response_model=schemas.QueryResponse)
def execute_nl_query(req: schemas.QueryRequest, background_tasks: BackgroundTasks, execute_async: bool = False, idempotency_key: str = Header(None), db: Session = Depends(get_db)):
    from ..stream.redis_client import publish_status, redis_client
    
    if idempotency_key:
        cache_key = f"idemp_query_{idempotency_key}"
        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)
            
    if req.channel_id:
        publish_status(req.channel_id, "validating", {"message": "Validating and planning query..."})
        
    conn = db.query(Connection).filter(Connection.id == req.connection_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
        
    try:
        # 1. Retrieve schema
        retriever = SchemaRetriever(db, req.connection_id)
        relevant_schema = retriever.retrieve_relevant_schema(req.question)
        
        # 1.5 Retrieve business context
        from ...ai.text_to_sql.business_context_retriever import BusinessContextRetriever
        biz_retriever = BusinessContextRetriever(db, req.connection_id)
        business_context = biz_retriever.retrieve_context(req.question)
        
        # 2. Text-to-SQL + AST Validation via Repair Loop
        repair_loop = SQLRepairLoop(conn.engine, db=db, connection_id=req.connection_id)
        safe_sql = repair_loop.generate_and_validate(
            req.question, 
            relevant_schema,
            previous_question=req.previous_question,
            previous_sql=req.previous_sql,
            business_context=business_context
        )
        
        # 2.5 Query Optimization
        from ...ai.text_to_sql.query_optimizer import QueryOptimizer
        optimizer = QueryOptimizer(schema=relevant_schema)
        safe_sql = optimizer.optimize(safe_sql)
        
        if req.channel_id:
            publish_status(req.channel_id, "executing", {"message": "Executing optimized SQL...", "sql": safe_sql})
            
        # 3. Execute Async or Sync
        if execute_async:
            from ...workers.long_running_queries import execute_query_task
            task = execute_query_task.delay(conn.id, safe_sql, req.channel_id)
            return schemas.QueryResponse(
                sql=safe_sql,
                task_id=task.id,
                status="running"
            )

        # Sync Execution
        connector = get_connector(conn)
        executor = QueryExecutor(connector)
        
        import time
        start_time = time.time()
        result = executor.execute(safe_sql)
        elapsed = time.time() - start_time
        
        from ...main import query_execution_latency
        query_execution_latency.observe(elapsed)
        
        if req.channel_id:
            publish_status(req.channel_id, "done", {"message": "Query complete."})
        
        # 4. Audit Log
        background_tasks.add_task(
            log_audit,
            db=Session(db.get_bind()),
            connection_id=conn.id,
            action="execute_nl_query",
            sql=safe_sql,
            status="success",
            execution_time_ms=result["execution_time_ms"]
        )
        
        response_data = schemas.QueryResponse(
            sql=safe_sql,
            columns=result["columns"],
            rows=result["rows"],
            row_count=result["row_count"],
            execution_time_ms=result["execution_time_ms"]
        )
        
        if idempotency_key:
            # Pydantic v2 uses model_dump(), falling back to dict() if v1
            try:
                dumped = response_data.model_dump()
            except AttributeError:
                dumped = response_data.dict()
            redis_client.setex(f"idemp_query_{idempotency_key}", 3600, json.dumps(dumped))
            
        return response_data
    except Exception as e:
        from ...main import query_errors_total
        query_errors_total.inc()
        
        if req.channel_id:
            publish_status(req.channel_id, "error", {"message": str(e)})
            
        background_tasks.add_task(
            log_audit,
            db=Session(db.get_bind()),
            connection_id=req.connection_id,
            action="execute_nl_query",
            sql="N/A",
            status="error",
            error_message=str(e)
        )
        raise HTTPException(status_code=400, detail=str(e))
from celery.result import AsyncResult
from ...workers.celery_app import celery_app

@router.get("/task/{task_id}")
def get_task_status(task_id: str):
    task_result = AsyncResult(task_id, app=celery_app)
    if task_result.state == 'PENDING':
        return {"status": "pending"}
    elif task_result.state != 'FAILURE':
        if task_result.ready():
            return {"status": "completed", "result": task_result.result}
        else:
            return {"status": "running"}
    else:
        # Something went wrong in the background job
        return {"status": "error", "error_message": str(task_result.info)}
