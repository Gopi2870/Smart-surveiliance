from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from schemas.camera import CameraCreate, CameraUpdate, CameraResponse
import services.camera_service as camera_service
from ai.camera_manager import camera_manager

router = APIRouter(prefix="/cameras", tags=["Cameras"])

@router.get("/", response_model=List[CameraResponse])
def read_cameras(db: Session = Depends(get_db)):
    return camera_service.get_cameras(db)

@router.post("/", response_model=CameraResponse)
def create_camera(camera: CameraCreate, db: Session = Depends(get_db)):
    return camera_service.create_camera(db=db, camera=camera)

@router.put("/{camera_id}", response_model=CameraResponse)
def update_camera(camera_id: int, camera: CameraUpdate, db: Session = Depends(get_db)):
    db_camera = camera_service.update_camera(db, camera_id, camera)
    if db_camera is None:
        raise HTTPException(status_code=404, detail="Camera not found")
    # Update manager if it's currently active
    if camera.rtsp_url is not None and camera_id in camera_manager.cameras:
        camera_manager.add_camera(camera_id, camera.rtsp_url)
    return db_camera

@router.delete("/{camera_id}")
def delete_camera(camera_id: int, db: Session = Depends(get_db)):
    camera_manager.remove_camera(camera_id)
    db_camera = camera_service.delete_camera(db, camera_id)
    if db_camera is None:
        raise HTTPException(status_code=404, detail="Camera not found")
    return {"message": "Camera deleted successfully"}

@router.post("/{camera_id}/test")
def test_camera_connection(camera_id: int, db: Session = Depends(get_db)):
    cam = camera_service.get_camera(db, camera_id)
    if not cam or not cam.rtsp_url:
        return {"success": False, "message": "Camera source missing"}
    import cv2
    src = int(cam.rtsp_url) if str(cam.rtsp_url).isdigit() else cam.rtsp_url
    cap = cv2.VideoCapture(src)
    ok = cap.isOpened()
    if ok:
        ret, _ = cap.read()
        ok = ret
        cap.release()
    return {"success": ok, "message": "Connection Successful!" if ok else "Failed to connect to camera feed."}

@router.put("/{camera_id}/toggle-enable")
def toggle_enable_camera(camera_id: int, db: Session = Depends(get_db)):
    cam = camera_service.get_camera(db, camera_id)
    if not cam:
        raise HTTPException(status_code=404, detail="Camera not found")
    new_status = "Offline" if cam.status == "Online" else "Online"
    cam.status = new_status
    db.commit()
    db.refresh(cam)
    if new_status == "Online" and cam.rtsp_url:
        camera_manager.add_camera(cam.id, cam.rtsp_url)
    else:
        camera_manager.remove_camera(cam.id)
    return cam
