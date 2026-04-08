# detection/detector.py
# YOLO inference wrapper
# Extracted from original: model() call + class name check inside the for-loop

from typing import List, Dict, Any
import numpy as np
from ultralytics import YOLO
from config.settings import CONF_THRESHOLD, PERSON_CLASS_NAMES


def load_model(model_path: str) -> YOLO:
    """Load YOLO model and print detected class names."""
    model = YOLO(model_path)
    print("\n  Model class names:")
    for idx, name in model.names.items():
        print(f"    [{idx}] {name}")
    return model


def detect_persons(model: YOLO, frame: np.ndarray) -> List[Dict[str, Any]]:
    """
    Run YOLO inference on one frame.
    Returns list of raw detections (before any filtering):
      [{ bbox:[x1,y1,x2,y2], conf:float, cx:int, cy:int }, ...]
    """
    results = model(frame, verbose=False, conf=CONF_THRESHOLD)[0]
    detections = []

    for box in results.boxes:
        cls_name = model.names[int(box.cls[0])].lower()
        if cls_name not in PERSON_CLASS_NAMES:
            continue

        x1, y1, x2, y2 = map(int, box.xyxy[0])
        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2

        detections.append({
            "bbox": [x1, y1, x2, y2],
            "conf": float(box.conf[0]),
            "cx": cx,
            "cy": cy,
        })

    return detections
