import cv2
import os
import uuid
from datetime import datetime
from ai.model_loader import model_loader
from ai.utils import format_detection_box, draw_annotations, detect_fire, is_empty_scene, MIN_WEAPON_CONFIDENCE, MIN_IOU_THRESHOLD, logger

class ImageDetector:
    def __init__(self):
        pass

    def detect(self, image_path: str):
        model = model_loader.get_model()
        if not model or not os.path.exists(image_path):
            return [], None, 0.0
            
        img = cv2.imread(image_path)
        if img is None:
            return [], None, 0.0
            
        is_empty, reason = is_empty_scene(img, source_path=image_path)
        if is_empty:
            logger.info(f"Rejected: {reason}")
            return [], None, 0.0
            
        start_time = datetime.now()
        results = model(image_path, conf=MIN_WEAPON_CONFIDENCE, iou=MIN_IOU_THRESHOLD, agnostic_nms=True, imgsz=640, verbose=False)
        proc_time = (datetime.now() - start_time).total_seconds()
        
        detections = []
        model_names = model.names if hasattr(model, 'names') else {}
        frame_shape = img.shape
        
        if len(results) > 0 and hasattr(results[0], 'boxes'):
            for box in results[0].boxes:
                det = format_detection_box(box, model_names, source_path=image_path, frame_shape=frame_shape, frame=img)
                if det:
                    detections.append(det)
                    
        fire_dets = detect_fire(img, source_path=image_path)
        detections.extend(fire_dets)
        
        if not detections:
            logger.info("No weapon detected.")
                    
        annotated_path = None
        if detections and img is not None:
            annotated_img = draw_annotations(img, detections)
            os.makedirs("uploads/snapshots", exist_ok=True)
            fname = f"img_det_{uuid.uuid4().hex[:8]}.jpg"
            full_path = os.path.join("uploads/snapshots", fname)
            cv2.imwrite(full_path, annotated_img)
            annotated_path = f"/static/snapshots/{fname}"
                
        return detections, annotated_path, round(proc_time, 3)

image_detector = ImageDetector()
