from .celery_app import celery_app
from ..platform_db.database import SessionLocal
from ..platform_db.models.connection import Connection
from ..api.connections.router import get_connector
from ..db.query_executor import QueryExecutor

@celery_app.task(bind=True, name="backend.workers.long_running_queries.execute_query")
def execute_query_task(self, connection_id: int, sql: str, channel_id: str = None):
    """
    Executes a long running query in the background.
    """
    db = SessionLocal()
    try:
        from ..api.stream.redis_client import publish_status
        
        if channel_id:
            publish_status(channel_id, "running", {"message": "Executing query in background..."})
            
        conn = db.query(Connection).filter(Connection.id == connection_id).first()
        if not conn:
            raise Exception("Connection not found")
            
        connector = get_connector(conn)
        executor = QueryExecutor(connector)
        
        result = executor.execute(sql)
        
        if channel_id:
            publish_status(channel_id, "done", {"message": "Background query complete."})
            
        return result
    except Exception as e:
        if channel_id:
            publish_status(channel_id, "error", {"message": str(e)})
        # Rethrow to mark task as failed
        raise e
    finally:
        db.close()
