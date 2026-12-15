import os
from services import crud
import schemas
from ai.image_detector import image_detector
from ai.video_detector import video_detector
from ai.report_generator import generate_pdf_report
from database import SessionLocal
from models import Detection

def process_incident(incident_id: int):
    db = SessionLocal()
    incident = crud.get_incident(db, incident_id)
    if not incident:
        db.close()
        return

    try:
        ext = os.path.splitext(incident.file_path)[1].lower()
        if ext in ['.mp4', '.avi', '.mov', '.mkv']:
            detections, proc_media, timeline, snap, proc_time, raw_dets = video_detector.detect(incident.file_path)
            if proc_media:
                incident.file_path = proc_media
        else:
            detections, proc_media, proc_time = image_detector.detect(incident.file_path)
            if proc_media:
                incident.file_path = proc_media
                
        if not detections:
            db.delete(incident)
            db.commit()
            return
                
        db.commit()
            
        db_detections = []
        for det in detections:
            d = Detection(
                incident_id=incident.id,
                detection_type=det['detection_type'],
                confidence=det['confidence'],
                severity=det['severity'],
                bbox_x=det.get('bbox_x'),
                bbox_y=det.get('bbox_y'),
                bbox_w=det.get('bbox_w'),
                bbox_h=det.get('bbox_h'),
                frame_number=det.get('frame_number'),
                user_id=incident.user_id,
                camera_id=incident.camera_id
            )
            db.add(d)
            db_detections.append(d)
            
        db.commit()
        for d in db_detections:
            db.refresh(d)
            
        report_path = generate_pdf_report(incident, db_detections)
        crud.create_report(db, incident.id, report_path)
        
        crud.update_incident_status(db, incident.id, "Completed")
        
        if db_detections:
            has_fire = any(d.detection_type == "Fire" for d in db_detections)
            has_knife = any(d.detection_type == "Knife" for d in db_detections)
            has_weapon = any(d.detection_type not in ["Fire", "Knife"] and d.severity == "Critical" for d in db_detections)
            if has_fire and has_knife:
                title = "🚨 CRITICAL ALERT: Fire & Knife Detected!"
                msg = f"EMERGENCY ALERT: Both Fire and Knife detected in {incident.file_name}! Immediate emergency intervention required."
            elif has_fire and has_weapon:
                title = "🚨 CRITICAL ALERT: Fire & Weapon Detected!"
                msg = f"EMERGENCY ALERT: Both Fire and Weapon detected in {incident.file_name}! Immediate intervention required."
            elif has_fire:
                title = "🔥 CRITICAL ALERT: Fire Detected!"
                msg = f"FIRE ALERT: Fire detected in {incident.file_name}. Immediate response required."
            elif has_knife:
                title = "🔪 CRITICAL ALERT: Knife Detected!"
                msg = f"SECURITY ALERT: Knife detected in {incident.file_name}. Security intervention needed immediately."
            elif has_weapon or any(d.severity == "Critical" for d in db_detections):
                title = "🔫 CRITICAL ALERT: Weapon Detected!"
                msg = f"SECURITY ALERT: Armed threat detected in {incident.file_name}."
            else:
                title = "New Detections Found"
                msg = f"Incident {incident.id} ({incident.file_name}) analyzed: {len(db_detections)} threat/hazard detections."
            crud.create_notification(db, incident.user_id, title, msg)
            crud.log_activity(db, incident.user_id, action="Detection Completed", target_type="Incident", target_id=incident.id)
            
    except Exception as e:
        crud.update_incident_status(db, incident.id, "Failed")
        print(f"Error processing incident {incident.id}: {e}")
    finally:
        db.close()
