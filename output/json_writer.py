# output/json_writer.py
# Saves the gym state snapshot to output/latest.json
# Frontend / backend reads this file to get current gym data.
#
# JSON schema written to disk:
# {
#   "timestamp": "2024-01-15T10:30:00Z",
#   "fps": 24.3,
#   "summary": {
#     "total_people": 7,
#     "on_equipment": 5,
#     "wandering": 2,
#     "filtered_false_positives": 3,
#     "equipment_occupied": 4,
#     "equipment_free": 2
#   },
#   "people": [
#     { "id":1, "bbox":[x1,y1,x2,y2], "confidence":0.87,
#       "center":[cx,cy], "on_equipment":true,
#       "equipment_label":"Treadmill 1" }
#   ],
#   "equipment": {
#     "treadmill_1": { "label":"Treadmill 1", "occupied":true, "count":1,
#                      "roi":{"x":100,"y":80,"w":160,"h":280} }
#   }
# }

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List

from config.settings import JSON_OUTPUT_PATH, JSON_WRITE_INTERVAL


# Module-level throttle timestamp
_last_write_time = 0.0


def build_snapshot(
    persons: List[Dict[str, Any]],
    roi_status: Dict[str, Any],
    rois: List[dict],
    filtered_count: int,
    fps: float,
) -> Dict[str, Any]:
    """
    Assemble the full snapshot dict from pipeline outputs.
    This is the canonical data structure consumed by frontend/backend.
    """
    on_equip  = sum(1 for p in persons if p["on_equipment"])
    occ_count = sum(1 for v in roi_status.values() if v["occupied"])

    return {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "fps": round(fps, 2),
        "summary": {
            "total_people":            len(persons),
            "on_equipment":            on_equip,
            "wandering":               len(persons) - on_equip,
            "filtered_false_positives": filtered_count,
            "equipment_occupied":      occ_count,
            "equipment_free":          len(roi_status) - occ_count,
        },
        "people": [
            {
                "id":              i + 1,
                "bbox":            p["bbox"],
                "confidence":      round(p["conf"], 4),
                "center":          [p["cx"], p["cy"]],
                "on_equipment":    p["on_equipment"],
                "equipment_label": p["equipment_label"],
            }
            for i, p in enumerate(persons)
        ],
        "equipment": {
            roi["id"]: {
                "label":    roi_status[roi["id"]]["label"],
                "occupied": roi_status[roi["id"]]["occupied"],
                "count":    roi_status[roi["id"]]["count"],
                "roi":      {"x": roi["x"], "y": roi["y"],
                             "w": roi["w"], "h": roi["h"]},
            }
            for roi in rois
            if roi["id"] in roi_status
        },
    }


def write_snapshot(snapshot: Dict[str, Any]) -> None:
    """
    Write snapshot to JSON_OUTPUT_PATH at most once per JSON_WRITE_INTERVAL seconds.
    Uses atomic write (temp file → rename) so readers never see a partial file.
    """
    global _last_write_time

    now = time.monotonic()
    if now - _last_write_time < JSON_WRITE_INTERVAL:
        return
    _last_write_time = now

    out_path = Path(JSON_OUTPUT_PATH)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    tmp_path = out_path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    tmp_path.replace(out_path)   # atomic on same filesystem
