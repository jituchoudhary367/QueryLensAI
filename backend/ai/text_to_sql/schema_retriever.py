from sqlalchemy.orm import Session
from ...platform_db.models.schema import TableMetadata
from typing import List, Dict

class SchemaRetriever:
    def __init__(self, db: Session, connection_id: int):
        self.db = db
        self.connection_id = connection_id

    def retrieve_relevant_schema(self, query: str) -> List[Dict]:
        """
        In a full implementation, this uses pgvector to find relevant tables
        based on the embedding of the natural language query.
        For Phase 1 initial logic, we'll fetch all tables for the connection 
        and filter them heuristically if the schema is large.
        """
        # Fetch all tables for this connection
        tables = self.db.query(TableMetadata).filter(TableMetadata.connection_id == self.connection_id).all()
        
        # Simple keyword matching heuristic (placeholder for vector search)
        relevant_tables = []
        query_lower = query.lower()
        
        for table in tables:
            # If query mentions table name, include it
            if table.table_name.lower() in query_lower:
                relevant_tables.append(table)
                continue
            
            # If query mentions a column name, include the table
            for col in table.columns:
                if col.column_name.lower() in query_lower:
                    relevant_tables.append(table)
                    break
                    
        # If heuristic fails to find anything, return all tables (fallback)
        if not relevant_tables:
            relevant_tables = tables
            
        return [self._format_table(t) for t in relevant_tables]
        
    def _format_table(self, table: TableMetadata) -> Dict:
        return {
            "table_name": table.table_name,
            "columns": [
                {
                    "name": c.column_name,
                    "type": c.data_type,
                    "primary_key": c.is_primary_key
                } for c in table.columns
            ]
        }
