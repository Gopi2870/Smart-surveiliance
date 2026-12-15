import cv2
import os
import uuid
from datetime import datetime

SNAPSHOT_DIR = "uploads/snapshots"
RECORDING_DIR = "uploads/recordings"

def save_snapshot(frame, camera_id):
    """
    Saves a snapshot and returns the file path.
    """
    os.makedirs(SNAPSHOT_DIR, exist_ok=True)
    filename = f"cam_{camera_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}.jpg"
    filepath = os.path.join(SNAPSHOT_DIR, filename)
    cv2.imwrite(filepath, frame)
    return filepath
