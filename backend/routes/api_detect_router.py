from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
import os
import shutil
from datetime import datetime
import database, schemas, auth
from services import crud
from ai.image_detector import image_detector
from ai.video_detector import video_detector
from ai.report_generator import generate_pdf_report
from models import Detection

router = APIRouter(prefix="/api/detect", tags=["AI Detection API"])

UPLOAD_DIR = "uploads/media"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/image")
async def detect_image_endpoint(
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    allowed_exts = [".jpg", ".jpeg", ".png", ".bmp", ".webp"]
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed_exts:
        raise HTTPException(status_code=400, detail="Invalid image file format")

    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    safe_name = f"api_img_{timestamp}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, safe_name)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    detections, annotated_path, proc_time = image_detector.detect(file_path)
    if not detections:
        return {
            "incident_id": None,
            "annotated_image": f"/static/media/{safe_name}",
            "weapon_class": "No Weapon Detected",
            "confidence_score": 0.0,
            "processing_time": proc_time,
            "detections": [],
            "report_url": None
        }

    db_incident = crud.create_incident(db, current_user.id, file.filename, file_path)
    crud.log_activity(db, current_user.id, action="API Image Detection", target_type="Incident", target_id=db_incident.id)

    if annotated_path:
        db_incident.file_path = annotated_path
        db.commit()

    db_dets = []
    for det in detections:
        d = Detection(
            incident_id=db_incident.id,
            detection_type=det['detection_type'],
            confidence=det['confidence'],
            severity=det['severity'],
            bbox_x=det.get('bbox_x'),
            bbox_y=det.get('bbox_y'),
            bbox_w=det.get('bbox_w'),
            bbox_h=det.get('bbox_h'),
            user_id=current_user.id
        )
        db.add(d)
        db_dets.append(d)
    db.commit()
    for d in db_dets:
        db.refresh(d)

    rep_path = generate_pdf_report(db_incident, db_dets)
    crud.create_report(db, db_incident.id, rep_path)
    crud.update_incident_status(db, db_incident.id, "Completed")

    top_class = "None"
    top_conf = 0.0
    if detections:
        top_class = detections[0]['detection_type']
        top_conf = detections[0]['confidence']
        has_fire = any(d['detection_type'] == "Fire" for d in detections)
        has_knife = any(d['detection_type'] == "Knife" for d in detections)
        has_weapon = any(d['detection_type'] not in ["Fire", "Knife"] and d['severity'] == "Critical" for d in detections)
        
        if has_fire and has_knife:
            title = "🚨 CRITICAL ALERT: Fire & Knife Detected!"
            msg = f"EMERGENCY ALERT: Both Fire and Knife detected in {file.filename}! Immediate action required."
        elif has_fire and has_weapon:
            title = "🚨 CRITICAL ALERT: Fire & Weapon Detected!"
            msg = f"EMERGENCY ALERT: Both Fire and Weapon detected in {file.filename}! Immediate action required."
        elif has_fire:
            title = "🔥 CRITICAL ALERT: Fire Detected!"
            msg = f"FIRE ALERT: Fire detected in {file.filename} ({top_conf*100:.1f}% confidence)."
        elif has_knife:
            title = "🔪 CRITICAL ALERT: Knife Detected!"
            msg = f"SECURITY ALERT: Knife detected in {file.filename} ({top_conf*100:.1f}% confidence)."
        elif has_weapon or any(d['severity'] == "Critical" for d in detections):
            title = "🔫 CRITICAL ALERT: Weapon Detected!"
            msg = f"SECURITY ALERT: Armed threat detected in {file.filename} ({top_conf*100:.1f}% confidence)."
        else:
            title = "New Detection"
            msg = f"Image {file.filename} detected {top_class} ({top_conf})"
        crud.create_notification(db, current_user.id, title, msg)

    return {
        "incident_id": db_incident.id,
        "annotated_image": annotated_path or f"/static/media/{safe_name}",
        "weapon_class": top_class,
        "confidence_score": top_conf,
        "processing_time": proc_time,
        "detections": detections,
        "report_url": rep_path
    }

@router.post("/video")
async def detect_video_endpoint(
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    allowed_exts = [".mp4", ".avi", ".mov", ".mkv", ".webm"]
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed_exts:
        raise HTTPException(status_code=400, detail="Invalid video file format")

    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    safe_name = f"api_vid_{timestamp}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, safe_name)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    detections, proc_vid_url, timeline, snap_path, proc_time, raw_dets = video_detector.detect(file_path)
    if not detections:
        return {
            "incident_id": None,
            "original_video": f"/static/media/{safe_name}",
            "processed_video": proc_vid_url or f"/static/media/{safe_name}",
            "weapon_labels": ["No Weapon Detected"],
            "bounding_boxes": [],
            "confidence_scores": [],
            "total_detections": 0,
            "processing_time": proc_time,
            "detection_timeline": timeline,
            "snapshot": snap_path,
            "report_url": None
        }

    db_incident = crud.create_incident(db, current_user.id, file.filename, file_path)
    crud.log_activity(db, current_user.id, action="API Video Detection", target_type="Incident", target_id=db_incident.id)

    if proc_vid_url:
        db_incident.file_path = proc_vid_url
        db.commit()

    db_dets = []
    for det in detections:
        d = Detection(
            incident_id=db_incident.id,
            detection_type=det['detection_type'],
            confidence=det['confidence'],
            severity=det['severity'],
            bbox_x=det.get('bbox_x'),
            bbox_y=det.get('bbox_y'),
            bbox_w=det.get('bbox_w'),
            bbox_h=det.get('bbox_h'),
            frame_number=det.get('frame_number'),
            user_id=current_user.id
        )
        db.add(d)
        db_dets.append(d)
    db.commit()
    for d in db_dets:
        db.refresh(d)

    rep_path = generate_pdf_report(db_incident, db_dets)
    crud.create_report(db, db_incident.id, rep_path)
    crud.update_incident_status(db, db_incident.id, "Completed")

    if detections:
        has_fire = any(d['detection_type'] == "Fire" for d in detections)
        has_knife = any(d['detection_type'] == "Knife" for d in detections)
        has_weapon = any(d['detection_type'] not in ["Fire", "Knife"] and d['severity'] == "Critical" for d in detections)
        
        if has_fire and has_knife:
            title = "🚨 CRITICAL ALERT: Fire & Knife Detected!"
            msg = f"EMERGENCY ALERT: Both Fire and Knife detected in video {file.filename}! Immediate action required."
        elif has_fire and has_weapon:
            title = "🚨 CRITICAL ALERT: Fire & Weapon Detected!"
            msg = f"EMERGENCY ALERT: Both Fire and Weapon detected in video {file.filename}! Immediate action required."
        elif has_fire:
            title = "🔥 CRITICAL ALERT: Fire Detected!"
            msg = f"FIRE ALERT: Fire detected in video {file.filename}. Immediate response required."
        elif has_knife:
            title = "🔪 CRITICAL ALERT: Knife Detected!"
            msg = f"SECURITY ALERT: Knife detected in video {file.filename}. Dispatch security immediately!"
        elif has_weapon or any(d['severity'] == "Critical" for d in detections):
            title = "🔫 CRITICAL ALERT: Weapon Detected!"
            msg = f"SECURITY ALERT: Armed threat detected in video {file.filename}."
        else:
            title = "Video Detection"
            msg = f"Video {file.filename} analyzed: {len(detections)} threat types found."
        crud.create_notification(db, current_user.id, title, msg)

    return {
        "incident_id": db_incident.id,
        "original_video": f"/static/media/{safe_name}",
        "processed_video": proc_vid_url or f"/static/media/{safe_name}",
        "weapon_labels": list(set(d['detection_type'] for d in detections)),
        "bounding_boxes": detections,
        "confidence_scores": [d['confidence'] for d in detections],
        "total_detections": len(raw_dets),
        "processing_time": proc_time,
        "detection_timeline": timeline,
        "snapshot": snap_path,
        "report_url": rep_path
    }
