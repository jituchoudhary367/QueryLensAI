from celery import shared_task
from ..platform_db.database import SessionLocal
from ..platform_db.models.connection import Connection
from ..platform_db.models.schema import TableMetadata
from ..api.schema.router import get_connection_uri
from ..db.schema_extractor import extract_schema

@shared_task
def check_schema_drift():
    """
    Periodically checks for schema drift across all active connections.
    If the live database schema differs from the stored metadata, marks
    the connection's schema_status as 'stale'.
    """
    db = SessionLocal()
    try:
        connections = db.query(Connection).all()
        for conn in connections:
            try:
                uri = get_connection_uri(conn)
                live_schema = extract_schema(uri)
                
                # Fetch stored schema
                stored_tables = db.query(TableMetadata).filter(TableMetadata.connection_id == conn.id).all()
                
                # Simple drift detection: Table counts or names differ
                drift_detected = False
                if len(live_schema) != len(stored_tables):
                    drift_detected = True
                else:
                    live_table_names = {t["table_name"] for t in live_schema}
                    stored_table_names = {t.table_name for t in stored_tables}
                    
                    if live_table_names != stored_table_names:
                        drift_detected = True
                    else:
                        # Could add deep column inspection here
                        pass
                
                if drift_detected and conn.schema_status != "stale":
                    conn.schema_status = "stale"
                    db.commit()
                    
            except Exception as e:
                # If connection fails, we don't necessarily mark it stale, maybe just unreachable
                pass
    finally:
        db.close()
