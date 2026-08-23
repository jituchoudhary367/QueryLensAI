from sqlalchemy import create_engine, MetaData
from sqlalchemy.engine import Engine
from typing import Dict, Any, List

def extract_schema(connection_uri: str) -> List[Dict[str, Any]]:
    """
    Reflects the database schema using SQLAlchemy and returns a structured representation.
    """
    engine = create_engine(connection_uri)
    metadata = MetaData()
    metadata.reflect(bind=engine)
    
    schema_info = []
    
    for table_name, table in metadata.tables.items():
        columns = []
        for column in table.columns:
            columns.append({
                "name": column.name,
                "type": str(column.type),
                "primary_key": column.primary_key,
                "nullable": column.nullable,
                "foreign_keys": [
                    {
                        "target_table": fk.column.table.name,
                        "target_column": fk.column.name
                    }
                    for fk in column.foreign_keys
                ]
            })
            
        schema_info.append({
            "table_name": table_name,
            "columns": columns
        })
        
    return schema_info
