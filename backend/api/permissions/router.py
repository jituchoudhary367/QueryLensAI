from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from . import schemas
from ..deps import get_db
from ...platform_db.models.permissions import Permission
from ...platform_db.models.schema import TableMetadata, ColumnMetadata

router = APIRouter()

@router.get("/{connection_id}", response_model=List[schemas.PermissionResponse])
def get_permissions(connection_id: int, db: Session = Depends(get_db)):
    return db.query(Permission).filter(Permission.connection_id == connection_id).all()

@router.post("/batch", response_model=List[schemas.PermissionResponse])
def update_permissions_batch(batch: schemas.PermissionUpdateBatch, db: Session = Depends(get_db)):
    for update in batch.updates:
        perm = db.query(Permission).filter(
            Permission.connection_id == batch.connection_id,
            Permission.table_name == update.table_name,
            Permission.column_name == update.column_name
        ).first()
        
        if perm:
            perm.is_queryable = update.is_queryable
        else:
            new_perm = Permission(
                connection_id=batch.connection_id,
                table_name=update.table_name,
                column_name=update.column_name,
                is_queryable=update.is_queryable
            )
            db.add(new_perm)
            
    db.commit()
    return db.query(Permission).filter(Permission.connection_id == batch.connection_id).all()
