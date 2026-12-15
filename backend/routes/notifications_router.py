from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from services import crud
import database, schemas, auth

router = APIRouter(prefix="/notifications", tags=["notifications"])

@router.get("/", response_model=List[schemas.Notification])
def read_notifications(
    skip: int = 0, 
    limit: int = 50, 
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    return crud.get_notifications(db, user_id=current_user.id, skip=skip, limit=limit)

@router.put("/{notif_id}/read", response_model=schemas.Notification)
def mark_read(
    notif_id: int, 
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    # In real app, ensure notif belongs to current_user
    return crud.mark_notification_read(db, notif_id)
