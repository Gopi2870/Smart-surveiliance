from sqlalchemy.orm import Session
from models import Report
from ai.report_generator import generate_pdf_report
import os

def create_incident_report(db: Session, incident, detections):
    report_url = generate_pdf_report(incident, detections)
    # Check if already exists
    existing = db.query(Report).filter(Report.incident_id == incident.id).first()
    if existing:
        existing.file_path = report_url
        db.commit()
        db.refresh(existing)
        return existing
    db_rep = Report(incident_id=incident.id, file_path=report_url)
    db.add(db_rep)
    db.commit()
    db.refresh(db_rep)
    return db_rep

def get_all_reports(db: Session):
    return db.query(Report).order_by(Report.generated_at.desc()).all()
