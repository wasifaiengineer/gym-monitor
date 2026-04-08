# detection/motion.py
# Layer 3 — MOG2 background subtractor
# Extracted from original: bg_sub / motion_mask logic

import cv2
import numpy as np
from config.settings import (
    MOTION_HISTORY, MOG2_DETECT_SHADOWS, MOTION_FILL_RATIO
)

_KERNEL = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))


def create_bg_subtractor() -> cv2.BackgroundSubtractorMOG2:
    """Create the MOG2 background subtractor (called once at startup)."""
    return cv2.createBackgroundSubtractorMOG2(
        history=MOTION_HISTORY,
        detectShadows=MOG2_DETECT_SHADOWS,
    )


def get_motion_mask(bg_sub: cv2.BackgroundSubtractorMOG2, frame: np.ndarray) -> np.ndarray:
    """Apply frame to background model and return cleaned binary motion mask."""
    raw = bg_sub.apply(frame)
    return cv2.morphologyEx(raw, cv2.MORPH_OPEN, _KERNEL)


def box_has_motion(mask: np.ndarray, x1: int, y1: int, x2: int, y2: int) -> bool:
    """
    Return True if at least MOTION_FILL_RATIO of the bounding-box
    region contains moving pixels.
    """
    region = mask[y1:y2, x1:x2]
    if region.size == 0:
        return False
    return (np.count_nonzero(region) / region.size) >= MOTION_FILL_RATIO
