from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from . import schemas
from ..deps import get_db
from ...platform_db.models.connection import Connection
from ...db.connectors.sqlite_connector import SQLiteConnector
from ...db.connectors.postgres_connector import PostgresConnector
from ...db.connectors.mysql_connector import MySQLConnector
from ...db.connectors.sqlserver_connector import SQLServerConnector

router = APIRouter()

def get_connector(conn: Connection):
    if conn.engine == "sqlite":
        return SQLiteConnector({
            "database": conn.database
        })
    elif conn.engine == "postgres":
        return PostgresConnector({
            "host": conn.host,
            "port": conn.port,
            "database": conn.database,
            "username": conn.username,
            "password": conn.password
        })
    elif conn.engine == "mysql":
        return MySQLConnector({
            "host": conn.host,
            "port": conn.port,
            "database": conn.database,
            "username": conn.username,
            "password": conn.password
        })
    elif conn.engine == "sqlserver":
        return SQLServerConnector({
            "host": conn.host,
            "port": conn.port,
            "database": conn.database,
            "username": conn.username,
            "password": conn.password
        })
    raise HTTPException(status_code=400, detail=f"Unsupported engine {conn.engine}")

@router.post("/", response_model=schemas.ConnectionResponse, status_code=status.HTTP_201_CREATED)
def create_connection(connection_in: schemas.ConnectionCreate, db: Session = Depends(get_db)):
    db_obj = Connection(
        name=connection_in.name,
        engine=connection_in.engine,
        host=connection_in.host,
        port=connection_in.port,
        database=connection_in.database,
        username=connection_in.username,
        password=connection_in.password,
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

@router.get("/", response_model=List[schemas.ConnectionResponse])
def list_connections(db: Session = Depends(get_db)):
    return db.query(Connection).all()

@router.get("/{connection_id}", response_model=schemas.ConnectionResponse)
def get_connection(connection_id: int, db: Session = Depends(get_db)):
    conn = db.query(Connection).filter(Connection.id == connection_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    return conn

@router.delete("/{connection_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_connection(connection_id: int, db: Session = Depends(get_db)):
    conn = db.query(Connection).filter(Connection.id == connection_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    db.delete(conn)
    db.commit()
    return None

@router.post("/{connection_id}/test", status_code=status.HTTP_200_OK)
def test_connection(connection_id: int, db: Session = Depends(get_db)):
    conn = db.query(Connection).filter(Connection.id == connection_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    connector = get_connector(conn)
    is_healthy = connector.test_connection()
    if not is_healthy:
        raise HTTPException(status_code=400, detail="Connection health check failed")
    return {"status": "healthy"}
