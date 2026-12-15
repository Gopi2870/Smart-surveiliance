import cv2
import os
import uuid
from datetime import datetime
from ai.model_loader import model_loader
from ai.utils import format_detection_box, draw_annotations, detect_fire, is_empty_scene, MIN_WEAPON_CONFIDENCE, MIN_IOU_THRESHOLD, logger

class VideoDetector:
    def __init__(self):
        pass

    def detect(self, video_path: str):
        model = model_loader.get_model()
        if not model or not os.path.exists(video_path):
            return [], None, [], None, 0.0, []

        start_time = datetime.now()
        cap = cv2.VideoCapture(video_path)
        
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        if fps <= 0: fps = 30
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        os.makedirs("uploads/recordings", exist_ok=True)
        os.makedirs("uploads/snapshots", exist_ok=True)
        
        vid_id = uuid.uuid4().hex[:8]
        out_filename = f"processed_vid_{vid_id}.mp4"
        out_path = os.path.join("uploads/recordings", out_filename)
        
        # Try H.264 avc1 codec for browser compatibility
        fourcc = cv2.VideoWriter_fourcc(*'avc1')
        out = cv2.VideoWriter(out_path, fourcc, fps, (width, height))
        if not out.isOpened():
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(out_path, fourcc, fps, (width, height))
            
        model_names = model.names if hasattr(model, 'names') else {}
        all_detections = []
        timeline = []
        snapshot_path = None
        frame_num = 0
        
        consecutive_counts = {}
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
                
            frame_num += 1
            is_empty, reason = is_empty_scene(frame, source_path=video_path)
            if is_empty:
                logger.info(f"Rejected: {reason}")
                consecutive_counts.clear()
                continue

            results = model(frame, conf=MIN_WEAPON_CONFIDENCE, iou=MIN_IOU_THRESHOLD, agnostic_nms=True, imgsz=640, verbose=False)
            frame_dets = []
            frame_shape = frame.shape
            current_cats = set()
            
            candidates = []
            if len(results) > 0 and hasattr(results[0], 'boxes'):
                for box in results[0].boxes:
                    det = format_detection_box(box, model_names, source_path=video_path, frame_shape=frame_shape, frame=frame)
                    if det:
                        candidates.append(det)
                        
            candidates.extend(detect_fire(frame, source_path=video_path))
            
            for det in candidates:
                cat = det['detection_type']
                current_cats.add(cat)
                consecutive_counts[cat] = consecutive_counts.get(cat, 0) + 1
                if consecutive_counts[cat] < 3:
                    logger.info(f"Prediction [{cat}] (conf: {det['confidence']:.2f}) -> Rejected: Failed Multi-Frame Validation ({consecutive_counts[cat]}/3 consecutive frames)")
                else:
                    logger.info(f"Accepted: Confirmed {cat} (conf: {det['confidence']:.2f})")
                    det['frame_number'] = frame_num
                    det['timestamp_sec'] = round(frame_num / fps, 2)
                    frame_dets.append(det)
                    all_detections.append(det)
                    
            for old_cat in list(consecutive_counts.keys()):
                if old_cat not in current_cats:
                    consecutive_counts[old_cat] = 0
                
            if frame_dets and snapshot_path is None:
                snap_fname = f"vid_snap_{vid_id}.jpg"
                snap_full = os.path.join("uploads/snapshots", snap_fname)
                cv2.imwrite(snap_full, draw_annotations(frame, frame_dets))
                snapshot_path = f"/static/snapshots/{snap_fname}"
                            
            if frame_dets:
                timeline.append({
                    "frame": frame_num,
                    "time": round(frame_num / fps, 2),
                    "detections": len(frame_dets),
                    "types": list(set(d['detection_type'] for d in frame_dets))
                })
                frame = draw_annotations(frame, frame_dets)
                
            if out.isOpened():
                out.write(frame)
                
        cap.release()
        if out.isOpened():
            out.release()
            
        proc_time = (datetime.now() - start_time).total_seconds()
        web_vid_path = f"/static/recordings/{out_filename}" if os.path.exists(out_path) else None
        
        # Deduplicate best detections for summary report
        best_dets = {}
        for d in all_detections:
            k = d.get('raw_label', d['detection_type'])
            if k not in best_dets or d['confidence'] > best_dets[k]['confidence']:
                best_dets[k] = d
                
        if not best_dets:
            logger.info("No weapon detected.")
                
        return list(best_dets.values()), web_vid_path, timeline, snapshot_path, round(proc_time, 2), all_detections

video_detector = VideoDetector()
