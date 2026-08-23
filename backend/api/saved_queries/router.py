from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..deps import get_db
from ...platform_db.models.saved_query import SavedQuery
from ...platform_db.models.connection import Connection
from . import schemas

router = APIRouter()

@router.get("/", response_model=List[schemas.SavedQueryResponse])
def list_saved_queries(connection_id: int = None, db: Session = Depends(get_db)):
    query = db.query(SavedQuery)
    if connection_id:
        query = query.filter(SavedQuery.connection_id == connection_id)
    return query.all()

@router.post("/", response_model=schemas.SavedQueryResponse)
def create_saved_query(req: schemas.SavedQueryCreate, db: Session = Depends(get_db)):
    conn = db.query(Connection).filter(Connection.id == req.connection_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
        
    saved_query = SavedQuery(
        name=req.name,
        description=req.description,
        connection_id=req.connection_id,
        question=req.question,
        sql_query=req.sql_query
    )
    db.add(saved_query)
    db.commit()
    db.refresh(saved_query)
    return saved_query

@router.delete("/{query_id}")
def delete_saved_query(query_id: int, db: Session = Depends(get_db)):
    sq = db.query(SavedQuery).filter(SavedQuery.id == query_id).first()
    if not sq:
        raise HTTPException(status_code=404, detail="Saved query not found")
    
    db.delete(sq)
    db.commit()
    return {"message": "Saved query deleted"}
