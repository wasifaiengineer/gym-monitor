# detection/filters.py
# Layer 1 — shape/geometry filter
# Layer 2 — exclusion zone filter
# Extracted from original: passes_shape_filter() + point_in_exclusion()

from typing import List, Tuple
from config.settings import (
    MIN_BOX_HEIGHT, MAX_BOX_HEIGHT,
    MIN_ASPECT_RATIO, MAX_ASPECT_RATIO,
    MAX_VERTICAL_POS,
)


def passes_shape_filter(x1: int, y1: int, x2: int, y2: int, frame_h: int) -> bool:
    """
    Layer 1 — reject detections that fail geometry checks:
      • bounding-box height out of range
      • aspect ratio too wide (likely equipment, not a person)
      • centre too close to bottom of frame
    """
    bw = x2 - x1
    bh = y2 - y1

    if bh < MIN_BOX_HEIGHT or bh > MAX_BOX_HEIGHT:
        return False

    aspect = bw / max(bh, 1)
    if aspect < MIN_ASPECT_RATIO or aspect > MAX_ASPECT_RATIO:
        return False

    cy = (y1 + y2) / 2
    if cy / frame_h > MAX_VERTICAL_POS:
        return False

    return True


def point_in_exclusion(cx: int, cy: int, exclusion_zones: List[dict]) -> bool:
    """
    Layer 2 — return True if (cx, cy) falls inside any exclusion rectangle.
    exclusion_zones: list of dicts with keys x, y, w, h
    """
    for zone in exclusion_zones:
        ex, ey, ew, eh = zone["x"], zone["y"], zone["w"], zone["h"]
        if ex <= cx <= ex + ew and ey <= cy <= ey + eh:
            return True
    return False
