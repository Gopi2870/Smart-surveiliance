from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import os
from services import crud
import database, auth, schemas, models

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/", response_model=List[schemas.Report])
def list_reports(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    # If admin, all reports. If user, only their reports.
    query = db.query(models.Report).join(models.Incident)
    if current_user.role.name != "Admin":
        query = query.filter(models.Incident.user_id == current_user.id)
    return query.order_by(models.Report.generated_at.desc()).offset(skip).limit(limit).all()

@router.get("/{incident_id}")
def download_report(
    incident_id: int, 
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    incident = crud.get_incident(db, incident_id)
    if not incident or not incident.report:
        raise HTTPException(status_code=404, detail="Report not found")
        
    if incident.user_id != current_user.id and current_user.role.name != "Admin":
        raise HTTPException(status_code=403, detail="Not authorized")
        
    file_path = incident.report.file_path
    
    # Extract filename from path (e.g. /reports/Report_INC_1.pdf -> Report_INC_1.pdf)
    file_name = os.path.basename(file_path)
    
    # Assuming file_path is relative to root like uploads/reports/Report_INC_1.pdf
    real_path = os.path.join("uploads", "reports", file_name)
    
    if not os.path.exists(real_path):
        raise HTTPException(status_code=404, detail="File not found on disk")
        
    crud.log_activity(db, current_user.id, action=f"Downloaded Report for Incident {incident_id}", target_type="Report", target_id=incident.report.id)
    
    return FileResponse(path=real_path, filename=file_name, media_type='application/pdf')
