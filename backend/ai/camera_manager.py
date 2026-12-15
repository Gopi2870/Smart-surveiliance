import cv2
import threading
import time

class CameraThread:
    def __init__(self, camera_id, rtsp_url):
        self.camera_id = camera_id
        # For testing, if rtsp_url is '0', use webcam
        self.rtsp_url = int(rtsp_url) if str(rtsp_url).isdigit() else rtsp_url
        self.cap = None
        self.latest_frame = None
        self.running = False
        self.lock = threading.Lock()
        self.thread = None

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._update, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def _update(self):
        while self.running:
            if self.cap is None or not self.cap.isOpened():
                self.cap = cv2.VideoCapture(self.rtsp_url)
                if not self.cap.isOpened():
                    time.sleep(2) # Retry delay
                    continue
            
            ret, frame = self.cap.read()
            if not ret:
                self.cap.release()
                self.cap = None
                time.sleep(1) # Reconnect delay
                continue
            
            with self.lock:
                self.latest_frame = frame
                
        if self.cap:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None
                
    def get_frame(self):
        with self.lock:
            if self.latest_frame is not None:
                return self.latest_frame.copy()
            return None

class CameraManager:
    def __init__(self):
        self.cameras = {} # camera_id -> CameraThread

    def add_camera(self, camera_id, rtsp_url):
        if camera_id in self.cameras:
            self.remove_camera(camera_id)
            
        cam_thread = CameraThread(camera_id, rtsp_url)
        cam_thread.start()
        self.cameras[camera_id] = cam_thread

    def remove_camera(self, camera_id):
        if camera_id in self.cameras:
            self.cameras[camera_id].stop()
            del self.cameras[camera_id]

    def get_frame(self, camera_id):
        if camera_id in self.cameras:
            return self.cameras[camera_id].get_frame()
        return None
        
    def stop_all(self):
        for cam_id in list(self.cameras.keys()):
            self.remove_camera(cam_id)

camera_manager = CameraManager()
