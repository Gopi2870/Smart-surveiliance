import cv2
import time
import logging
from ai.detector import detector
from ai.utils import draw_annotations, is_empty_scene, MIN_WEAPON_CONFIDENCE, MIN_IOU_THRESHOLD

logger = logging.getLogger("PredictionValidator")

class LiveDetector:
    def __init__(self):
        self.detector = detector
        self.latest_detections = {}
        self.consecutive_counts = {}
        self.MULTI_FRAME_REQUIRED = 3

    def process_frame(self, camera_id, frame):
        if frame is None:
            self.latest_detections[camera_id] = []
            return []
            
        if camera_id not in self.consecutive_counts:
            self.consecutive_counts[camera_id] = {}
            
        # Check for empty scene / camera noise / covered camera / dark room / blank wall
        is_empty, reason = is_empty_scene(frame)
        if is_empty:
            logger.info(f"Rejected: {reason}")
            self.consecutive_counts[camera_id].clear()
            self.latest_detections[camera_id] = []
            return []
            
        # Run YOLO inference with minimum configured confidence (0.80)
        results = self.detector.model(frame, conf=MIN_WEAPON_CONFIDENCE, iou=MIN_IOU_THRESHOLD, agnostic_nms=True, imgsz=640, verbose=False) if self.detector.model else []
        candidates = self.detector._parse_results(results[0], frame=frame) if len(results) > 0 else self.detector._parse_results(None, frame=frame)
        
        current_frame_categories = set()
        confirmed_detections = []
        
        for det in candidates:
            cat = det['detection_type']
            current_frame_categories.add(cat)
            
            # Increment multi-frame consecutive count
            self.consecutive_counts[camera_id][cat] = self.consecutive_counts[camera_id].get(cat, 0) + 1
            count = self.consecutive_counts[camera_id][cat]
            
            if count < self.MULTI_FRAME_REQUIRED:
                logger.info(f"Prediction [{cat}] (conf: {det['confidence']:.2f}) -> Rejected: Failed Multi-Frame Validation ({count}/{self.MULTI_FRAME_REQUIRED} consecutive frames)")
            else:
                logger.info(f"Accepted: Confirmed {cat} (conf: {det['confidence']:.2f})")
                confirmed_detections.append(det)
                
        # Reset count for any category that disappeared in the current frame
        for old_cat in list(self.consecutive_counts[camera_id].keys()):
            if old_cat not in current_frame_categories:
                self.consecutive_counts[camera_id][old_cat] = 0
                
        if not confirmed_detections:
            logger.info("No weapon detected.")
                
        self.latest_detections[camera_id] = confirmed_detections
        return confirmed_detections

    def draw_detections(self, frame, detections):
        return draw_annotations(frame, detections)

live_detector = LiveDetector()
