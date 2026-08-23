from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from . import schemas
from ..deps import get_db
from ...platform_db.models.connection import Connection
from ...platform_db.models.schema import TableMetadata, ColumnMetadata
from ...db.schema_extractor import extract_schema

router = APIRouter()

def get_connection_uri(conn: Connection) -> str:
    if conn.engine == "sqlite":
        return f"sqlite:///{conn.database}"
    elif conn.engine == "postgres":
        return f"postgresql://{conn.username}:{conn.password}@{conn.host}:{conn.port}/{conn.database}"
    elif conn.engine == "mysql":
        return f"mysql+pymysql://{conn.username}:{conn.password}@{conn.host}:{conn.port}/{conn.database}"
    elif conn.engine == "sqlserver":
        return f"mssql+pymssql://{conn.username}:{conn.password}@{conn.host}:{conn.port}/{conn.database}"
    raise ValueError("Unsupported engine")

@router.post("/extract/{connection_id}", response_model=schemas.SchemaExtractionResponse)
def trigger_extraction(connection_id: int, db: Session = Depends(get_db)):
    conn = db.query(Connection).filter(Connection.id == connection_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
        
    try:
        uri = get_connection_uri(conn)
        raw_schema = extract_schema(uri)
        
        # Clear old schema
        db.query(TableMetadata).filter(TableMetadata.connection_id == connection_id).delete()
        db.commit()
        
        # Save new schema
        for table_data in raw_schema:
            table_obj = TableMetadata(
                connection_id=connection_id,
                table_name=table_data["table_name"]
            )
            db.add(table_obj)
            db.flush() # To get table_obj.id
            
            for col_data in table_data["columns"]:
                col_obj = ColumnMetadata(
                    table_id=table_obj.id,
                    column_name=col_data["name"],
                    data_type=col_data["type"],
                    is_primary_key=1 if col_data["primary_key"] else 0
                )
                db.add(col_obj)
                
        db.commit()
        return schemas.SchemaExtractionResponse(status="success", tables_extracted=len(raw_schema))
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{connection_id}", response_model=List[schemas.TableSchema])
def get_schema(connection_id: int, db: Session = Depends(get_db)):
    tables = db.query(TableMetadata).filter(TableMetadata.connection_id == connection_id).all()
    result = []
    for t in tables:
        cols = [{"name": c.column_name, "type": c.data_type, "primary_key": bool(c.is_primary_key), "nullable": True} for c in t.columns]
        result.append(schemas.TableSchema(table_name=t.table_name, columns=cols))
    return result
