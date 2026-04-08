# tracking/roi_tracker.py
# Maps filtered person detections → equipment ROIs
# Extracted from original: point_in_roi() + roi_status dict building

from typing import List, Dict, Any, Tuple


def point_in_roi(cx: int, cy: int, roi: dict) -> bool:
    """Return True if centre point (cx, cy) is inside the ROI rectangle."""
    return (roi["x"] <= cx <= roi["x"] + roi["w"] and
            roi["y"] <= cy <= roi["y"] + roi["h"])


def assign_rois(
    persons: List[Dict[str, Any]],
    rois: List[dict],
) -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    """
    Tag each person with the ROI they occupy (first match wins).
    Build per-ROI occupancy status dict.

    Returns
    -------
    persons    — same list, each dict now has:
                   on_equipment: bool
                   equipment_label: str
    roi_status — { roi_id: { label, occupied, count } }
    """
    # Initialise status for every ROI
    roi_status: Dict[str, Dict[str, Any]] = {
        roi["id"]: {"label": roi["label"], "occupied": False, "count": 0}
        for roi in rois
    }

    for person in persons:
        cx, cy = person["cx"], person["cy"]
        matched = False

        for roi in rois:
            if point_in_roi(cx, cy, roi):
                person["on_equipment"]    = True
                person["equipment_label"] = roi["label"]
                roi_status[roi["id"]]["count"]    += 1
                roi_status[roi["id"]]["occupied"]  = True
                matched = True
                break

        if not matched:
            person["on_equipment"]    = False
            person["equipment_label"] = ""

    return persons, roi_status
