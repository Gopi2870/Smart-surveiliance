from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import get_db
import services.camera_service as camera_service
from ai.camera_manager import camera_manager
from ai.stream_processor import stream_generator

router = APIRouter(prefix="/stream", tags=["Streaming"])

@router.post("/start/{camera_id}")
def start_stream(camera_id: int, db: Session = Depends(get_db)):
    camera = camera_service.get_camera(db, camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    if not camera.rtsp_url:
        raise HTTPException(status_code=400, detail="Camera has no RTSP URL/source configured")
        
    camera_manager.add_camera(camera_id, camera.rtsp_url)
    
    camera.status = "Online"
    db.commit()
    return {"message": "Stream started successfully"}

@router.post("/stop/{camera_id}")
def stop_stream(camera_id: int, db: Session = Depends(get_db)):
    camera_manager.remove_camera(camera_id)
    camera = camera_service.get_camera(db, camera_id)
    if camera:
        camera.status = "Offline"
        db.commit()
    return {"message": "Stream stopped successfully"}

@router.get("/status")
def get_stream_status():
    return {"active_cameras": list(camera_manager.cameras.keys())}

@router.get("/feed/{camera_id}")
def video_feed(camera_id: int):
    # Endpoint to serve the MJPEG stream
    if camera_id not in camera_manager.cameras:
        # If not active, we shouldn't serve it. But maybe auto-start? 
        # For now, require it to be started.
        raise HTTPException(status_code=404, detail="Stream not started for this camera")
        
    return StreamingResponse(stream_generator(camera_id), media_type="multipart/x-mixed-replace; boundary=frame")
