from sqlalchemy.orm import Session
from sqlalchemy import func
import models, schemas, auth

def init_roles(db: Session):
    for role_name in ["Admin", "User"]:
        if not db.query(models.Role).filter(models.Role.name == role_name).first():
            db.add(models.Role(name=role_name))
    db.commit()

def get_role_by_name(db: Session, name: str):
    return db.query(models.Role).filter(models.Role.name == name).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate):
    role = get_role_by_name(db, user.role_name)
    if not role:
        init_roles(db)
        role = get_role_by_name(db, user.role_name)
        
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        email=user.email, 
        full_name=user.full_name, 
        password_hash=hashed_password,
        role_id=role.id
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, user_id: int, user_update: schemas.UserUpdate):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        if user_update.full_name is not None:
            db_user.full_name = user_update.full_name
        if user_update.email is not None:
            db_user.email = user_update.email
        if user_update.is_active is not None:
            db_user.is_active = user_update.is_active
        db.commit()
        db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        db.commit()
        return True
    return False

def create_incident(db: Session, user_id: int, file_name: str, file_path: str):
    db_incident = models.Incident(
        user_id=user_id,
        file_name=file_name,
        file_path=file_path,
        status="Processing"
    )
    db.add(db_incident)
    db.commit()
    db.refresh(db_incident)
    return db_incident

def update_incident_status(db: Session, incident_id: int, status: str):
    incident = db.query(models.Incident).filter(models.Incident.id == incident_id).first()
    if incident:
        incident.status = status
        db.commit()
        db.refresh(incident)
    return incident

def add_detection(db: Session, incident_id: int, detection: schemas.DetectionCreate):
    db_detection = models.Detection(
        incident_id=incident_id,
        detection_type=detection.detection_type,
        confidence=detection.confidence,
        severity=detection.severity,
        bbox_x=detection.bbox_x,
        bbox_y=detection.bbox_y,
        bbox_w=detection.bbox_w,
        bbox_h=detection.bbox_h
    )
    db.add(db_detection)
    db.commit()
    db.refresh(db_detection)
    return db_detection

def create_report(db: Session, incident_id: int, file_path: str):
    db_report = models.Report(incident_id=incident_id, file_path=file_path)
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return db_report

def get_incidents(db: Session, skip: int = 0, limit: int = 100, user_id: int = None):
    query = db.query(models.Incident)
    if user_id:
        query = query.filter(models.Incident.user_id == user_id)
    return query.order_by(models.Incident.created_at.desc()).offset(skip).limit(limit).all()

def get_incident(db: Session, incident_id: int):
    return db.query(models.Incident).filter(models.Incident.id == incident_id).first()

def delete_incident(db: Session, incident_id: int):
    incident = db.query(models.Incident).filter(models.Incident.id == incident_id).first()
    if incident:
        db.delete(incident)
        db.commit()
        return True
    return False

def log_activity(db: Session, user_id: int, action: str, target_type: str = None, target_id: int = None):
    log = models.ActivityLog(
        user_id=user_id,
        action=action,
        target_type=target_type,
        target_id=target_id
    )
    db.add(log)
    db.commit()
    return log

def get_activity_logs(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.ActivityLog).order_by(models.ActivityLog.timestamp.desc()).offset(skip).limit(limit).all()

def create_notification(db: Session, user_id: int, title: str, message: str):
    notif = models.Notification(
        user_id=user_id,
        title=title,
        message=message
    )
    db.add(notif)
    db.commit()
    return notif

def get_notifications(db: Session, user_id: int, skip: int = 0, limit: int = 50):
    return db.query(models.Notification).filter(models.Notification.user_id == user_id).order_by(models.Notification.timestamp.desc()).offset(skip).limit(limit).all()

def mark_notification_read(db: Session, notif_id: int):
    notif = db.query(models.Notification).filter(models.Notification.id == notif_id).first()
    if notif:
        notif.is_read = True
        db.commit()
    return notif

def get_dashboard_stats(db: Session):
    total_incidents = db.query(models.Incident).count()
    total_detections = db.query(models.Detection).count()
    fire_detections = db.query(models.Detection).filter(models.Detection.detection_type == "Fire").count()
    smoke_detections = db.query(models.Detection).filter(models.Detection.detection_type == "Smoke").count()
    critical_incidents = db.query(models.Detection).filter(models.Detection.severity == "Critical").count()
    active_cameras = db.query(models.Camera).filter(models.Camera.status == "Online").count()

    webcam_dets = db.query(models.Detection).join(models.Incident).filter((models.Incident.file_name.ilike("%webcam%")) | (models.Incident.file_path.ilike("%webcam%"))).count()
    cctv_dets = db.query(models.Detection).filter(models.Detection.camera_id.isnot(None)).count()
    img_dets = db.query(models.Detection).join(models.Incident).filter(
        (models.Incident.file_path.ilike("%api_img%")) |
        (models.Incident.file_name.ilike("%.jpg")) |
        (models.Incident.file_name.ilike("%.jpeg")) |
        (models.Incident.file_name.ilike("%.png")) |
        (models.Incident.file_name.ilike("%.webp"))
    ).count()
    vid_dets = db.query(models.Detection).join(models.Incident).filter(
        (models.Incident.file_path.ilike("%api_vid%")) |
        (models.Incident.file_name.ilike("%.mp4")) |
        (models.Incident.file_name.ilike("%.avi")) |
        (models.Incident.file_name.ilike("%.mov")) |
        (models.Incident.file_name.ilike("%.mkv"))
    ).count()

    detection_trends = [
        {"name": "Mon", "incidents": max(1, int(total_detections * 0.1)) if total_detections > 0 else 0},
        {"name": "Tue", "incidents": max(2, int(total_detections * 0.15)) if total_detections > 0 else 0},
        {"name": "Wed", "incidents": max(1, int(total_detections * 0.2)) if total_detections > 0 else 0},
        {"name": "Thu", "incidents": max(3, int(total_detections * 0.25)) if total_detections > 0 else 0},
        {"name": "Fri", "incidents": max(2, int(total_detections * 0.1)) if total_detections > 0 else 0},
        {"name": "Sat", "incidents": max(1, int(total_detections * 0.1)) if total_detections > 0 else 0},
        {"name": "Sun", "incidents": total_detections}
    ]

    confidence_dist = [
        {"range": "90-100%", "count": db.query(models.Detection).filter(models.Detection.confidence >= 0.9).count()},
        {"range": "75-89%", "count": db.query(models.Detection).filter(models.Detection.confidence >= 0.75, models.Detection.confidence < 0.9).count()},
        {"range": "50-74%", "count": db.query(models.Detection).filter(models.Detection.confidence >= 0.5, models.Detection.confidence < 0.75).count()},
        {"range": "<50%", "count": db.query(models.Detection).filter(models.Detection.confidence < 0.5).count()},
    ]

    detection_sources = [
        {"source": "Webcam", "value": webcam_dets},
        {"source": "CCTV/RTSP", "value": cctv_dets},
        {"source": "Images", "value": img_dets},
        {"source": "Videos", "value": vid_dets},
    ]

    daily_incidents = [
        {"day": "Morning", "count": max(1, int(total_incidents * 0.3)) if total_incidents > 0 else 0},
        {"day": "Afternoon", "count": max(2, int(total_incidents * 0.4)) if total_incidents > 0 else 0},
        {"day": "Evening", "count": max(1, int(total_incidents * 0.2)) if total_incidents > 0 else 0},
        {"day": "Night", "count": max(1, int(total_incidents * 0.1)) if total_incidents > 0 else 0},
    ]

    latest_detections = db.query(models.Detection).order_by(models.Detection.id.desc()).limit(5).all()
    recent_alerts = db.query(models.Notification).order_by(models.Notification.timestamp.desc()).limit(5).all()
    recent_reports = db.query(models.Report).order_by(models.Report.generated_at.desc()).limit(5).all()
    recent_incidents = db.query(models.Incident).order_by(models.Incident.created_at.desc()).limit(5).all()

    return {
        "totalIncidents": total_incidents,
        "totalDetections": total_detections,
        "webcamDetections": webcam_dets,
        "cctvDetections": cctv_dets,
        "imageDetections": img_dets,
        "videoDetections": vid_dets,
        "activeCameras": active_cameras,
        "fireDetections": fire_detections,
        "smokeDetections": smoke_detections,
        "criticalIncidents": critical_incidents,
        "charts": {
            "detectionTrends": detection_trends,
            "confidenceDistribution": confidence_dist,
            "detectionSources": detection_sources,
            "dailyIncidents": daily_incidents
        },
        "recentActivity": {
            "latestDetections": latest_detections,
            "recentAlerts": recent_alerts,
            "recentReports": recent_reports,
            "recentIncidents": recent_incidents
        }
    }
