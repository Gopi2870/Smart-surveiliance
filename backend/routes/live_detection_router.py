from fastapi import APIRouter, Depends, UploadFile, File, Form
from ai.live_detector import live_detector
from services.alert_service import process_live_detections
import cv2
import numpy as np

router = APIRouter(prefix="/live-detections", tags=["Live Detections"])

@router.get("/")
def get_live_detections():
    """
    Returns the latest detections for all active cameras.
    """
    return live_detector.latest_detections

@router.post("/frame")
async def analyze_live_frame(
    camera_id: int = Form(1),
    file: UploadFile = File(...)
):
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if frame is None:
        return {"detections": []}
        
    detections = live_detector.process_frame(camera_id, frame)
    target_keywords = ['fire', 'gun', 'knife', 'weapon', 'explosion', 'grenade', 'pistol', 'rifle', 'firearm', 'blade', 'bomb']
    if any(any(kw in str(d.get('detection_type', '')).lower() or kw in str(d.get('raw_label', '')).lower() for kw in target_keywords) for d in detections):
        process_live_detections(camera_id, detections, frame)
        
    return {"detections": detections}
