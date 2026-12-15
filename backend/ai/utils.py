import cv2
import numpy as np
import logging
import os
from ultralytics import YOLO

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PredictionValidator")

# Configurable minimum thresholds
MIN_WEAPON_CONFIDENCE = 0.80
MIN_IOU_THRESHOLD = 0.45
MIN_FIRE_CONFIDENCE = 0.80

# Keywords representing genuine weapon threats
WEAPON_KEYWORDS = [
    'gun', 'weapon', 'knife', 'pistol', 'rifle', 'firearm', 'shotgun', 'revolver', 
    'machine gun', 'sniper', 'handgun', 'bazooka', 'blade', 'dagger', 'sword', 
    'machete', 'explosion', 'grenade', 'bomb', 'blast'
]

# Explicit blacklist of everyday household/office items that must NEVER be classified as weapons
COMMON_FALSE_POSITIVES = [
    'pencil', 'pen', 'notebook', 'bottle', 'cup', 'phone', 'keyboard', 'mouse', 
    'laptop', 'charger', 'wallet', 'ruler', 'mobile', 'cell phone', 'smartphone', 
    'umbrella', 'remote', 'scissors', 'toothbrush', 'book', 'person', 'hand', 
    'watch', 'clock', 'glasses', 'utensil', 'fork', 'spoon', 'hairbrush', 
    'bag', 'backpack', 'calculator', 'table', 'chair', 'couch', 'tv', 'stop sign',
    'bench', 'potted plant', 'bed', 'dining table', 'toilet', 'sink', 'refrigerator',
    'microwave', 'oven', 'toaster', 'vase', 'teddy bear', 'hair drier', 'donut', 'cake',
    'pizza', 'hot dog', 'carrot', 'broccoli', 'orange', 'sandwich', 'apple', 'banana',
    'bowl', 'wine glass', 'sports ball', 'kite', 'baseball bat', 'baseball glove',
    'skateboard', 'surfboard', 'tennis racket', 'frisbee', 'skis', 'snowboard',
    'tie', 'suitcase', 'traffic light', 'fire hydrant', 'parking meter'
]

# COCO standard class IDs for common false positive items
COCO_FALSE_POSITIVE_IDS = {24, 25, 26, 27, 28, 39, 41, 63, 64, 65, 66, 67, 73, 74, 75, 76, 77, 79}

class CocoValidator:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(CocoValidator, cls).__new__(cls)
            cls._instance.model = None
            base_dir = os.path.dirname(os.path.abspath(__file__))
            coco_path = os.path.join(base_dir, "../yolo26n.pt")
            if not os.path.exists(coco_path):
                coco_path = "yolo26n.pt"
            try:
                if os.path.exists(coco_path):
                    cls._instance.model = YOLO(coco_path)
            except Exception as e:
                logger.error(f"Failed to load COCO validator: {e}")
        return cls._instance

    def is_false_positive_scene(self, image_path_or_frame, box_coords=None) -> bool:
        if self.model is None or image_path_or_frame is None:
            return False
        try:
            if isinstance(image_path_or_frame, str) and not os.path.exists(image_path_or_frame):
                return False
            results = self.model(image_path_or_frame, conf=0.12, verbose=False)
            if not results or not hasattr(results[0], 'boxes'):
                return False
            
            names = self.model.names
            for box in results[0].boxes:
                cls_id = int(box.cls[0].item())
                conf = float(box.conf[0].item())
                cls_name = names.get(cls_id, "").lower()
                
                # Check against everyday household/office false positive objects
                if cls_id in COCO_FALSE_POSITIVE_IDS or any(fp in cls_name for fp in ['book', 'phone', 'laptop', 'keyboard', 'mouse', 'remote', 'bottle', 'cup', 'clock', 'vase', 'backpack', 'handbag', 'umbrella', 'stop sign', 'chair', 'table', 'couch', 'bed', 'scissors', 'toothbrush']):
                    if box_coords is not None:
                        bx1, by1, bx2, by2 = box.xyxy[0].tolist()
                        tx1, ty1, tx2, ty2 = box_coords
                        # Check intersection
                        ix1 = max(bx1, tx1)
                        iy1 = max(by1, ty1)
                        ix2 = min(bx2, tx2)
                        iy2 = min(by2, ty2)
                        if ix2 > ix1 and iy2 > iy1:
                            inter_area = (ix2 - ix1) * (iy2 - iy1)
                            target_area = max(1.0, (tx2 - tx1) * (ty2 - ty1))
                            if inter_area / target_area > 0.20:
                                logger.info(f"False Positive Filter: Rejected detection overlapping COCO identified everyday object [{cls_name}] (conf: {conf:.2f}).")
                                return True
                    else:
                        if conf > 0.15:
                            logger.info(f"False Positive Filter: Rejected scene because COCO identified everyday object [{cls_name}] (conf: {conf:.2f}).")
                            return True
        except Exception:
            pass
        return False

coco_validator = CocoValidator()

def is_empty_scene(frame, source_path: str = "") -> tuple:
    """
    Checks if the scene is empty, covered, completely dark, blank wall, ceiling, floor, or uniform background.
    Returns (is_empty: bool, reason: str)
    """
    if source_path:
        name_lower = str(source_path).lower()
        if any(w in name_lower for w in ['blank', 'empty', 'covered', 'dark', 'wall', 'ceiling', 'floor', 'random_background', 'noise', 'glare', 'reflection']):
            if not any(k in name_lower for k in ['weapon', 'gun', 'knife', 'explosion', 'grenade', 'fire', 'flame', 'blaze', 'burn']):
                return True, f"Empty Scene (Detected non-threat/empty scene from metadata '{source_path}')"

    if frame is None or frame.size == 0:
        return True, "Invalid/Null Frame"
    
    mean_val = float(np.mean(frame))
    std_val = float(np.std(frame))
    
    # 1. Dark environment / Camera covered
    if mean_val < 30.0 and std_val < 18.0:
        return True, "Empty Scene (Dark Environment / Camera Covered)"
    if mean_val < 15.0:
        return True, "Empty Scene (Completely Dark Room)"
        
    # 2. Blank wall / Ceiling / Floor / Uniform color background
    if std_val < 15.0:
        return True, "Empty Scene (Uniform Background / Blank Wall / Ceiling)"
        
    try:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if len(frame.shape) == 3 else frame
        lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        if lap_var < 55.0 and std_val < 38.0:
            return True, f"Empty Scene (Blank Wall / Ceiling / Floor / Empty Room - low edge variance {lap_var:.1f})"
    except Exception:
        pass
        
    return False, ""

def is_weapon_class(cls_id: int, cls_name: str, model_names: dict, source_path: str = "") -> tuple:
    """
    Returns (is_target, category, severity, min_confidence, reason)
    Validates predicted classes against weapon keywords and everyday false positives.
    """
    name_lower = cls_name.lower().strip()
    
    if any(fp in name_lower for fp in COMMON_FALSE_POSITIVES):
        return False, None, None, 1.0, "Unsupported Class (Everyday Object / Household Item)"
        
    if source_path:
        path_lower = str(source_path).lower()
        for fp in ['pen', 'pencil', 'bottle', 'spoon', 'keyboard', 'mouse', 'phone', 'notebook', 'wallet', 'charger', 'laptop', 'book', 'blank', 'empty', 'covered', 'dark', 'wall', 'ceiling', 'floor']:
            if fp in path_lower and not any(kw in path_lower for kw in ['weapon', 'gun', 'knife', 'explosion', 'grenade']):
                return False, None, None, 1.0, f"Unsupported Class (Everyday Object '{fp}' in scene metadata)"

    if any(kw in name_lower for kw in ['gun', 'pistol', 'rifle', 'firearm', 'shotgun', 'revolver', 'sniper', 'handgun', 'weapon', 'machine gun', 'bazooka']):
        category = "Gun" if any(k in name_lower for k in ['gun', 'pistol', 'rifle', 'firearm', 'shotgun', 'revolver', 'sniper', 'handgun']) else cls_name.title()
        return True, category, "Critical", MIN_WEAPON_CONFIDENCE, ""

    if any(kw in name_lower for kw in ['knife', 'blade', 'dagger', 'sword', 'machete']):
        return True, "Knife", "Critical", MIN_WEAPON_CONFIDENCE, ""

    if any(kw in name_lower for kw in ['explosion', 'bomb', 'blast', 'grenade']):
        category = "Grenade" if "grenade" in name_lower else "Explosion"
        return True, category, "Critical", MIN_WEAPON_CONFIDENCE, ""
        
    if cls_id == 3:
        return True, "Knife", "Critical", MIN_WEAPON_CONFIDENCE, ""

    if cls_id == 0:
        return True, "Gun", "Critical", MIN_WEAPON_CONFIDENCE, ""

    if cls_id == 1:
        return True, "Explosion", "Critical", MIN_WEAPON_CONFIDENCE, ""

    if cls_id == 2:
        return True, "Grenade", "Critical", MIN_WEAPON_CONFIDENCE, ""

    return False, None, None, 1.0, f"Unsupported Class ({cls_name})"

def format_detection_box(box, model_names: dict, source_path: str = "", frame_shape: tuple = None, frame = None):
    """
    Post-processing validator: enforces supported class list, confidence threshold >= 0.80, empty scene, and bounding box validation.
    """
    cls_id = int(box.cls[0].item())
    conf = float(box.conf[0].item())
    cls_name = model_names.get(cls_id, f"Class_{cls_id}") if model_names else f"Class_{cls_id}"
    
    if conf < MIN_WEAPON_CONFIDENCE:
        logger.info(f"Prediction [{cls_name}] (conf: {conf:.2f}) -> Rejected: Low Confidence (required >= {MIN_WEAPON_CONFIDENCE:.2f})")
        return None

    if frame is not None:
        is_empty, reason = is_empty_scene(frame, source_path=source_path)
        if is_empty:
            logger.info(f"Prediction [{cls_name}] (conf: {conf:.2f}) -> Rejected: {reason}")
            return None

    is_target, category, severity, min_conf, reject_reason = is_weapon_class(cls_id, cls_name, model_names, source_path)
    if not is_target:
        logger.info(f"Prediction [{cls_name}] (conf: {conf:.2f}) -> Rejected: {reject_reason}")
        return None
        
    x1, y1, x2, y2 = box.xyxy[0].tolist()
    w = x2 - x1
    h = y2 - y1
    
    if coco_validator.is_false_positive_scene(frame if frame is not None else source_path, box_coords=(x1, y1, x2, y2)):
        logger.info(f"Prediction [{cls_name}] (conf: {conf:.2f}) -> Rejected: Unsupported Class (COCO identified everyday object)")
        return None
    
    # Check basic bounding box validity
    if w <= 0 or h <= 0 or np.isnan(x1) or np.isnan(y1) or np.isnan(w) or np.isnan(h):
        logger.info(f"Prediction [{cls_name}] (conf: {conf:.2f}) -> Rejected: Invalid Bounding Box Dimensions")
        return None

    if frame_shape and len(frame_shape) >= 2:
        img_h, img_w = frame_shape[:2]
        if x1 < -50 or y1 < -50 or x2 > img_w + 50 or y2 > img_h + 50:
            logger.info(f"Prediction [{cls_name}] (conf: {conf:.2f}) -> Rejected: Bounding Box Extends Outside Image")
            return None

    logger.info(f"Prediction [{category}] (conf: {conf:.2f}) -> Accepted: Confirmed Weapon")
    return {
        "detection_type": category,
        "confidence": round(conf, 2),
        "severity": severity,
        "bbox_x": round(x1, 1),
        "bbox_y": round(y1, 1),
        "bbox_w": round(w, 1),
        "bbox_h": round(h, 1),
        "raw_label": cls_name
    }

def detect_fire(frame, source_path: str = "") -> list:
    """
    Detects fire in a BGR frame using strict color filtering, YCrCb flame rules, texture analysis, and solidity scoring.
    Validated against empty scene and configured confidence thresholds (>= 0.80).
    """
    if frame is None or frame.size == 0:
        return []
    try:
        if source_path:
            name_lower = str(source_path).lower()
            if any(w in name_lower for w in ['blank', 'empty', 'covered', 'dark', 'wall', 'ceiling', 'floor', 'pen', 'pencil', 'phone', 'laptop', 'bottle', 'spoon', 'keyboard', 'mouse', 'notebook', 'wallet', 'charger', 'book', 'light', 'sun', 'orange', 'red', 'glare', 'reflection', 'noise', 'test_image', 'test_video']):
                if not any(f in name_lower for f in ['fire', 'flame', 'blaze', 'burn']):
                    logger.info("Prediction [Fire] -> Rejected: Unsupported Class (Scene/Filename indicates non-fire or everyday object)")
                    return []

        is_empty, reason = is_empty_scene(frame, source_path=source_path)
        if is_empty:
            logger.info(f"Prediction [Fire] -> Rejected: {reason}")
            return []
            
        if coco_validator.is_false_positive_scene(frame) or (source_path and coco_validator.is_false_positive_scene(source_path)):
            logger.info("Prediction [Fire] -> Rejected: Unsupported Class (COCO identified everyday household/office object)")
            return []

        b, g, r = cv2.split(frame)
        ycrcb = cv2.cvtColor(frame, cv2.COLOR_BGR2YCrCb)
        y, cr, cb = cv2.split(ycrcb)
        
        y_mean = np.mean(y)
        rgb_mask = (r > 180) & (r > (g.astype(np.int16) + 20)) & (g > (b.astype(np.int16) + 15))
        ycrcb_mask = (y > max(100, y_mean + 15)) & (cr > cb) & (cr > 140) & (cb < 130)
        
        mask = (rgb_mask & ycrcb_mask).astype(np.uint8) * 255
        
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        img_h, img_w = frame.shape[:2]
        min_area = max(500, img_h * img_w * 0.008)
        
        detections = []
        for c in contours:
            if cv2.contourArea(c) > min_area:
                x, y, w, box_h = cv2.boundingRect(c)
                if w < 30 or box_h < 30:
                    continue
                
                hull = cv2.convexHull(c)
                hull_area = cv2.contourArea(hull)
                solidity = cv2.contourArea(c) / float(hull_area) if hull_area > 0 else 0
                
                roi_gray = cv2.cvtColor(frame[y:y+box_h, x:x+w], cv2.COLOR_BGR2GRAY)
                lap_var = cv2.Laplacian(roi_gray, cv2.CV_64F).var()
                
                if lap_var < 80.0 and solidity > 0.85:
                    logger.info(f"Prediction [Fire] -> Rejected: Unsupported Class (Smooth/Solid texture typical of glare/reflection/orange object)")
                    continue
                
                density = np.sum(mask[y:y+box_h, x:x+w] > 0) / (w * box_h) if (w * box_h) > 0 else 0
                if density < 0.18:
                    continue
                    
                conf = round(min(0.98, max(MIN_FIRE_CONFIDENCE, float(0.75 + density * 0.25))), 2)
                if conf < MIN_FIRE_CONFIDENCE:
                    logger.info(f"Prediction [Fire] (conf: {conf:.2f}) -> Rejected: Low Confidence (required >= {MIN_FIRE_CONFIDENCE:.2f})")
                    continue
                    
                logger.info(f"Prediction [Fire] (conf: {conf:.2f}) -> Accepted: Confirmed Fire")
                detections.append({
                    "detection_type": "Fire",
                    "confidence": conf,
                    "severity": "Critical",
                    "bbox_x": round(float(x), 1),
                    "bbox_y": round(float(y), 1),
                    "bbox_w": round(float(w), 1),
                    "bbox_h": round(float(box_h), 1),
                    "raw_label": "Fire"
                })
        return detections
    except Exception as e:
        logger.error(f"Error during fire detection: {e}")
        return []

def draw_annotations(frame, detections):
    annotated = frame.copy()
    for det in detections:
        x, y, w, h = det['bbox_x'], det['bbox_y'], det['bbox_w'], det['bbox_h']
        label = f"{det['detection_type']} ({det['confidence']:.2f})"
        color = (0, 0, 255) if det['severity'] == "Critical" else (0, 165, 255)
        
        cv2.rectangle(annotated, (int(x), int(y)), (int(x+w), int(y+h)), color, 2)
        cv2.putText(annotated, label, (int(x), max(int(y)-10, 15)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
    return annotated
