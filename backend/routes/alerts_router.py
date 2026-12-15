from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import schemas
from models import Notification

router = APIRouter(prefix="/alerts", tags=["Alerts"])

@router.get("/", response_model=List[schemas.Notification])
def get_alerts(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    """
    Get all alerts (notifications that have an alert_type).
    """
    alerts = db.query(Notification).filter(Notification.alert_type.isnot(None)).order_by(Notification.timestamp.desc()).offset(skip).limit(limit).all()
    return alerts

@router.get("/{alert_id}", response_model=schemas.Notification)
def get_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(Notification).filter(Notification.id == alert_id).first()
    return alert
