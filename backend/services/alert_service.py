import time
from database import SessionLocal
from models import Incident, Detection, Notification, Camera
from services.recording_service import save_snapshot

ALERT_COOLDOWN = 8 # seconds
last_alerts = {}

def process_live_detections(camera_id: int, detections: list, frame):
    if not detections or frame is None:
        return
    from ai.utils import is_empty_scene
    is_empty, _ = is_empty_scene(frame)
    if is_empty:
        return

    db = SessionLocal()
    try:
        target_keywords = [
            'fire', 'gun', 'knife', 'weapon', 'explosion', 'grenade',
            'pistol', 'rifle', 'firearm', 'shotgun', 'revolver',
            'sniper', 'handgun', 'blade', 'dagger', 'sword', 'machete', 'bomb'
        ]
        critical_detections = [
            d for d in detections
            if any(kw in str(d.get('detection_type', '')).lower() or kw in str(d.get('raw_label', '')).lower() for kw in target_keywords)
        ]
        
        for det in critical_detections:
            raw_type = det['detection_type']
            alert_type = raw_type
            severity = det['severity']
            
            key = (camera_id, alert_type)
            now = time.time()
            if key in last_alerts and now - last_alerts[key] < ALERT_COOLDOWN:
                continue
            
            last_alerts[key] = now
            
            snapshot_path = save_snapshot(frame, camera_id)
            camera = db.query(Camera).filter(Camera.id == camera_id).first()
            location = camera.camera_location if camera else "Live Feed"
            
            incident = Incident(
                camera_id=camera_id,
                file_name=f"Live Alert - {alert_type}",
                file_path=snapshot_path,
                location=location,
                status="Completed"
            )
            db.add(incident)
            db.commit()
            db.refresh(incident)
            
            db_detection = Detection(
                incident_id=incident.id,
                detection_type=alert_type,
                confidence=det['confidence'],
                severity=severity,
                bbox_x=det.get('bbox_x'),
                bbox_y=det.get('bbox_y'),
                bbox_w=det.get('bbox_w'),
                bbox_h=det.get('bbox_h'),
                camera_id=camera_id
            )
            db.add(db_detection)
            
            cam_name = camera.camera_name if camera else f"Camera {camera_id}"
            if alert_type == "Fire":
                title = "🔥 CRITICAL ALERT: Fire Detected!"
                msg = f"🚨 EMERGENCY: {cam_name} detected FIRE ({(det['confidence']*100):.1f}% confidence). Immediate response required!"
            elif alert_type == "Knife":
                title = "🔪 CRITICAL ALERT: Knife Detected!"
                msg = f"🚨 SECURITY ALERT: {cam_name} detected a KNIFE ({(det['confidence']*100):.1f}% confidence). Armed threat alert!"
            elif alert_type in ["Gun", "Weapon Detected", "Explosion", "Grenade"]:
                title = f"🔫 CRITICAL ALERT: {alert_type}!"
                msg = f"🚨 ARMED THREAT: {cam_name} detected {alert_type} ({(det['confidence']*100):.1f}% confidence)."
            else:
                title = f"🚨 Alert: {alert_type}"
                msg = f"{cam_name} detected {alert_type} ({(det['confidence']*100):.1f}% confidence)."
                
            notification = Notification(
                camera_id=camera_id,
                incident_id=incident.id,
                alert_type=alert_type,
                severity=severity,
                title=title,
                message=msg
            )
            db.add(notification)
            db.commit()
    finally:
        db.close()

def create_camera_status_alert(camera_id: int, status: str):
    db = SessionLocal()
    try:
        cam = db.query(Camera).filter(Camera.id == camera_id).first()
        alert_type = "Camera Reconnected" if status == "Online" else "Camera Offline"
        sev = "Low" if status == "Online" else "Medium"
        notif = Notification(
            camera_id=camera_id,
            alert_type=alert_type,
            severity=sev,
            title=f"Camera Status: {alert_type}",
            message=f"Camera {cam.camera_name if cam else camera_id} is now {status}."
        )
        db.add(notif)
        db.commit()
    finally:
        db.close()
