from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from services import crud
import database, schemas, auth

router = APIRouter(prefix="/incidents", tags=["incidents"])

@router.get("/", response_model=List[schemas.Incident])
def read_incidents(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    incidents = crud.get_incidents(db, skip=skip, limit=limit, user_id=current_user.id)
    return incidents

@router.get("/dashboard-stats")
def read_dashboard_stats(
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    # In a real app, you might want to scope stats by user or admin
    stats = crud.get_dashboard_stats(db)
    return stats

@router.get("/{incident_id}", response_model=schemas.Incident)
def read_incident(
    incident_id: int, 
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    db_incident = crud.get_incident(db, incident_id=incident_id)
    if db_incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    if db_incident.user_id != current_user.id and current_user.role.name != "Admin":
         raise HTTPException(status_code=403, detail="Not authorized to view this incident")
    return db_incident

@router.delete("/{incident_id}")
def delete_incident(
    incident_id: int, 
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    db_incident = crud.get_incident(db, incident_id=incident_id)
    if db_incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    if db_incident.user_id != current_user.id and current_user.role.name != "Admin":
         raise HTTPException(status_code=403, detail="Not authorized to delete this incident")
         
    success = crud.delete_incident(db, incident_id=incident_id)
    crud.log_activity(db, current_user.id, action=f"Delete Incident {incident_id}", target_type="Incident", target_id=incident_id)
    return {"message": "Incident deleted successfully"}
