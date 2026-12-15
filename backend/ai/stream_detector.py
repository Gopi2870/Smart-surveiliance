from ai.detector import detector
from ai.live_detector import live_detector

class StreamDetector:
    def __init__(self):
        self.live_detector = live_detector

    def analyze_stream_frame(self, camera_id, frame):
        return self.live_detector.process_frame(camera_id, frame)

stream_detector = StreamDetector()
