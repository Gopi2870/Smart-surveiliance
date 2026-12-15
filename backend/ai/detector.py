from ai.model_loader import model_loader
from ai.image_detector import image_detector
from ai.video_detector import video_detector
from ai.utils import format_detection_box, detect_fire, is_empty_scene
import os
import cv2

class Detector:
    def __init__(self):
        pass

    @property
    def model(self):
        return model_loader.get_model()

    def detect_image(self, image_path):
        dets, _, _ = image_detector.detect(image_path)
        return dets

    def detect_video(self, video_path):
        dets, _, _, _, _, _ = video_detector.detect(video_path)
        return dets

    def _parse_results(self, result, source_path: str = "", frame=None):
        from ai.utils import logger
        if frame is None and result is not None and hasattr(result, 'orig_img') and result.orig_img is not None:
            frame = result.orig_img
        if frame is None and source_path and os.path.exists(source_path):
            frame = cv2.imread(source_path)
            
        if frame is not None:
            is_empty, reason = is_empty_scene(frame, source_path=source_path)
            if is_empty:
                logger.info(f"Rejected: {reason}")
                return []
                
        frame_shape = frame.shape if frame is not None else None
        detections = []
        try:
            model_names = self.model.names if self.model and hasattr(self.model, 'names') else {}
        except Exception:
            model_names = {}
            
        if result is not None and hasattr(result, 'boxes'):
            for box in result.boxes:
                det = format_detection_box(box, model_names, source_path=source_path, frame_shape=frame_shape, frame=frame)
                if det:
                    detections.append(det)
                    
        if frame is not None:
            fire_dets = detect_fire(frame, source_path=source_path)
            detections.extend(fire_dets)
            
        if not detections:
            logger.info("No weapon detected.")
            
        return detections

detector = Detector()
