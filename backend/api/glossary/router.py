from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from . import schemas
from ..deps import get_db
from ...platform_db.models.glossary import GlossaryTerm

router = APIRouter()

@router.post("/", response_model=schemas.GlossaryTermResponse)
def create_term(term: schemas.GlossaryTermCreate, db: Session = Depends(get_db)):
    db_term = GlossaryTerm(**term.dict())
    db.add(db_term)
    db.commit()
    db.refresh(db_term)
    return db_term

@router.get("/", response_model=List[schemas.GlossaryTermResponse])
def get_terms(connection_id: int, db: Session = Depends(get_db)):
    return db.query(GlossaryTerm).filter(GlossaryTerm.connection_id == connection_id).all()
