from sqlalchemy.orm import Session
from models import Detection, Incident
import schemas

def get_detections_by_incident(db: Session, incident_id: int):
    return db.query(Detection).filter(Detection.incident_id == incident_id).all()

def add_incident_detection(db: Session, incident_id: int, det_data: dict, user_id=None, camera_id=None):
    db_det = Detection(
        incident_id=incident_id,
        detection_type=det_data.get('detection_type', 'Weapon Detected'),
        confidence=det_data.get('confidence', 0.0),
        severity=det_data.get('severity', 'Low'),
        bbox_x=det_data.get('bbox_x'),
        bbox_y=det_data.get('bbox_y'),
        bbox_w=det_data.get('bbox_w'),
        bbox_h=det_data.get('bbox_h'),
        frame_number=det_data.get('frame_number'),
        user_id=user_id,
        camera_id=camera_id
    )
    db.add(db_det)
    db.commit()
    db.refresh(db_det)
    return db_det
