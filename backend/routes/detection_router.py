from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
import os
import shutil
from datetime import datetime
from services import crud
import database, schemas, auth, models
from ai.inference_pipeline import process_incident
from ai.image_detector import image_detector
from ai.video_detector import video_detector

router = APIRouter(prefix="/analyze", tags=["analyze"])

UPLOAD_DIR = "uploads/media"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/", response_model=schemas.Incident)
async def analyze_upload(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    # Validate file type
    allowed_extensions = [".jpg", ".jpeg", ".png", ".mp4", ".avi", ".mov"]
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail="Invalid file type")

    # Save file
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    safe_filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    if file_ext in [".jpg", ".jpeg", ".png", ".bmp", ".webp"]:
        detections, _, _ = image_detector.detect(file_path)
    else:
        detections, _, _, _, _, _ = video_detector.detect(file_path)

    if not detections:
        return models.Incident(
            id=0,
            user_id=current_user.id,
            file_name=file.filename,
            file_path=file_path,
            status="Rejected - No Detections",
            created_at=datetime.utcnow()
        )

    # Create incident in DB
    db_incident = crud.create_incident(db, current_user.id, file.filename, file_path)
    crud.log_activity(db, current_user.id, action="Upload File", target_type="Incident", target_id=db_incident.id)

    # Trigger background processing
    background_tasks.add_task(process_incident, db_incident.id)

    return db_incident
