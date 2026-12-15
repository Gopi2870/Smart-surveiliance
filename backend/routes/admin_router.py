from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from services import crud
import database, schemas, auth

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/users", response_model=List[schemas.User])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db), current_admin: schemas.User = Depends(auth.get_current_active_admin)):
    users = crud.get_users(db, skip=skip, limit=limit)
    return users

@router.put("/users/{user_id}", response_model=schemas.User)
def update_user(user_id: int, user_update: schemas.UserUpdate, db: Session = Depends(database.get_db), current_admin: schemas.User = Depends(auth.get_current_active_admin)):
    updated_user = crud.update_user(db, user_id=user_id, user_update=user_update)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    crud.log_activity(db, current_admin.id, action=f"Update User {user_id}", target_type="User", target_id=user_id)
    return updated_user

@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(database.get_db), current_admin: schemas.User = Depends(auth.get_current_active_admin)):
    if current_admin.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    success = crud.delete_user(db, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    crud.log_activity(db, current_admin.id, action=f"Delete User {user_id}", target_type="User", target_id=user_id)
    return {"message": "User deleted"}

@router.get("/incidents", response_model=List[schemas.Incident])
def read_all_incidents(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db), current_admin: schemas.User = Depends(auth.get_current_active_admin)):
    incidents = crud.get_incidents(db, skip=skip, limit=limit) # user_id=None gets all
    return incidents

@router.delete("/incidents/{incident_id}")
def delete_incident(incident_id: int, db: Session = Depends(database.get_db), current_admin: schemas.User = Depends(auth.get_current_active_admin)):
    success = crud.delete_incident(db, incident_id=incident_id)
    if not success:
        raise HTTPException(status_code=404, detail="Incident not found")
    crud.log_activity(db, current_admin.id, action=f"Delete Incident {incident_id}", target_type="Incident", target_id=incident_id)
    return {"message": "Incident deleted"}

@router.get("/logs", response_model=List[schemas.ActivityLog])
def read_logs(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db), current_admin: schemas.User = Depends(auth.get_current_active_admin)):
    return crud.get_activity_logs(db, skip=skip, limit=limit)
