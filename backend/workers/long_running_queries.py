from .celery_app import celery_app
from ..platform_db.database import SessionLocal
from ..platform_db.models.connection import Connection
from ..api.connections.router import get_connector
from ..db.query_executor import QueryExecutor

@celery_app.task(bind=True, name="backend.workers.long_running_queries.execute_query")
def execute_query_task(self, connection_id: int, sql: str):
    """
    Executes a long running query in the background.
    """
    db = SessionLocal()
    try:
        conn = db.query(Connection).filter(Connection.id == connection_id).first()
        if not conn:
            raise Exception("Connection not found")
            
        connector = get_connector(conn)
        executor = QueryExecutor(connector)
        
        result = executor.execute(sql)
        return result
    except Exception as e:
        # Rethrow to mark task as failed
        raise e
    finally:
        db.close()
