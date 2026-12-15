import os
from ai.image_detector import image_detector
from ai.video_detector import video_detector

class DetectionService:
    def __init__(self):
        self.model_version = "YOLOv8-weapon-pro-1.0"

    def analyze_file(self, file_path: str, filename: str):
        ext = os.path.splitext(file_path)[1].lower()
        if ext in ['.mp4', '.avi', '.mov', '.mkv']:
            dets, web_path, timeline, snap, proc_time, _ = video_detector.detect(file_path)
            return {
                "file_name": filename,
                "detection_type": dets[0]['detection_type'] if dets else "None",
                "confidence": dets[0]['confidence'] if dets else 0.0,
                "severity": dets[0]['severity'] if dets else "None",
                "processing_time": proc_time,
                "model_version": self.model_version,
                "bounding_boxes": dets,
                "processed_media": web_path,
                "snapshot": snap
            }
        else:
            dets, snap, proc_time = image_detector.detect(file_path)
            return {
                "file_name": filename,
                "detection_type": dets[0]['detection_type'] if dets else "None",
                "confidence": dets[0]['confidence'] if dets else 0.0,
                "severity": dets[0]['severity'] if dets else "None",
                "processing_time": proc_time,
                "model_version": self.model_version,
                "bounding_boxes": dets,
                "processed_media": snap,
                "snapshot": snap
            }

detection_service = DetectionService()
