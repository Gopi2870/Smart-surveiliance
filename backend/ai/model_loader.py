from ultralytics import YOLO
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ModelLoader")

class ModelLoader:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelLoader, cls).__new__(cls)
            cls._instance.model = None
            cls._instance.error_message = None
            try:
                cls._instance._load_model()
            except Exception as e:
                logger.error(f"Initial model check: {e}")
        return cls._instance

    def _load_model(self):
        if self.model is not None:
            return
            
        base_dir = os.path.dirname(os.path.abspath(__file__))
        possible_paths = [
            os.path.join(base_dir, "models/best.pt"),
            os.path.join(base_dir, "../models/best.pt"),
            "models/best.pt",
            "best.pt"
        ]
        
        model_path = None
        for p in possible_paths:
            if os.path.exists(p):
                model_path = p
                break
                
        if not model_path:
            self.error_message = "Custom AI model not found."
            logger.error(f"{self.error_message} Automatic fallback to pretrained models is disabled.")
            self.model = None
            raise FileNotFoundError(self.error_message)
                
        try:
            logger.info(f"Loading custom AI model from {model_path}...")
            loaded_model = YOLO(model_path)
            names = getattr(loaded_model, 'names', {})
            logger.info(f"Model Path: {model_path}")
            logger.info(f"Model Names: {names}")
            logger.info(f"Number of Classes: {len(names)}")
            
            expected_classes = {0: 'gun', 1: 'explosion', 2: 'grenade', 3: 'knife'}
            actual_classes = {int(k): str(v).lower().strip() for k, v in names.items()}
            
            if actual_classes != expected_classes:
                msg = f"Configuration error: Loaded classes {names} do not match trained dataset ({expected_classes}). Unsupported classes found."
                logger.error(msg)
                self.error_message = msg
                self.model = None
                raise RuntimeError(msg)
                
            self.model = loaded_model
            self.error_message = None
            logger.info("Custom AI model verified and loaded successfully.")
        except (FileNotFoundError, RuntimeError):
            raise
        except Exception as e:
            self.error_message = f"Failed to load custom AI model: {e}"
            logger.error(self.error_message)
            self.model = None
            raise RuntimeError(self.error_message)

    def get_model(self):
        if self.model is None:
            if self.error_message:
                raise RuntimeError(self.error_message)
            self._load_model()
        return self.model

# Expose a singleton instance
model_loader = ModelLoader()
# Model loader initialized

