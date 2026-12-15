import cv2
import time
from ai.camera_manager import camera_manager
from ai.live_detector import live_detector
# We will import alert_service dynamically or use a callback to avoid circular dependencies

def stream_generator(camera_id: int):
    """
    Generator function that yields JPEG encoded frames for MJPEG streaming.
    It processes frames through the live_detector.
    """
    frame_count = 0
    # Run AI inference every N frames to save CPU
    INFERENCE_INTERVAL = 5 
    
    # Store the last detections to draw on frames between inferences
    current_detections = []

    while True:
        frame = camera_manager.get_frame(camera_id)
        if frame is None:
            time.sleep(0.1)
            continue

        if frame_count % INFERENCE_INTERVAL == 0:
            current_detections = live_detector.process_frame(camera_id, frame)
            
            # Here we could trigger alerts if detections contain critical items
            if current_detections:
                from services.alert_service import process_live_detections
                process_live_detections(camera_id, current_detections, frame.copy())

        # Draw bounding boxes
        if current_detections:
            frame = live_detector.draw_detections(frame, current_detections)

        # Encode to JPEG
        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue
            
        frame_bytes = buffer.tobytes()
        
        # Yield in multipart format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
               
        frame_count += 1
        time.sleep(0.03) # Limit to ~30 fps
