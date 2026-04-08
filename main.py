"""
main.py  —  Entry point
========================
Run with:  python main.py
"""

import json
import sys

from config.settings import (
    RTSP_URL, RTSP_USER, RTSP_PASS,
    MODEL_PATH, USE_MOTION_FILTER,
    CONF_THRESHOLD, MIN_BOX_HEIGHT, MAX_BOX_HEIGHT,
    MIN_ASPECT_RATIO, MAX_ASPECT_RATIO,
    ROI_SOURCE_WIDTH, ROI_SOURCE_HEIGHT,
)
from utils.stream       import build_rtsp_url, open_stream, get_frame_size, scale_rois
from detection.detector import load_model
from detection.motion   import create_bg_subtractor
from core.pipeline      import run_pipeline


ROI_JSON = "D:/Freelancing/gym_monitor/config/rois.json"


def main() -> None:
    # ── Load ROI config ───────────────────────────────────────────────────
    with open(ROI_JSON) as f:
        roi_data = json.load(f)

    # Support both "rois" and "equipment_rois" key names in JSON
    rois       = roi_data.get("rois", roi_data.get("equipment_rois", []))
    excl_zones = roi_data.get("exclusion_zones", [])

    if not rois:
        print("  WARNING: No ROIs loaded. Check your JSON key name.")
        print(f"  Available keys in JSON: {list(roi_data.keys())}")

    # ── Load YOLO model ───────────────────────────────────────────────────
    model = load_model(MODEL_PATH)

    # ── Open stream ───────────────────────────────────────────────────────
    rtsp_url = build_rtsp_url(RTSP_URL, RTSP_USER, RTSP_PASS)
    cap      = open_stream(rtsp_url)

    if not cap.isOpened():
        print("  ERROR: Cannot open stream.")
        sys.exit(1)

    fw, fh, probe_frame = get_frame_size(cap)
    if fw == 0 or fh == 0:
        print("  ERROR: Cannot read frame from stream.")
        cap.release()
        sys.exit(1)

    print(f"  Stream ready — {fw}x{fh}")

    # ── ROI Diagnostic ────────────────────────────────────────────────────
    if rois:
        sample = rois[0]
        print("\n── ROI Diagnostic ──")
        print(f"  First ROI      : label={sample.get('label','?')}  "
              f"x={sample['x']} y={sample['y']} w={sample['w']} h={sample['h']}")
        print(f"  Stream res     : {fw} x {fh}")
        print(f"  Declared source: {ROI_SOURCE_WIDTH} x {ROI_SOURCE_HEIGHT}")
        print(f"  ROI x as % of source width : {sample['x'] / ROI_SOURCE_WIDTH * 100:.1f}%")
        print(f"  ROI x as % of stream width : {sample['x'] / fw * 100:.1f}%")
        print("  → If '% of source width' matches where the ROI visually sits,")
        print("    ROI_SOURCE_WIDTH/HEIGHT in settings.py are correct.")
        print("────────────────────\n")

    # ── Scale ROIs to actual stream resolution ────────────────────────────
    rois, excl_zones = scale_rois(
        rois, excl_zones,
        stream_w=fw, stream_h=fh,
        source_w=ROI_SOURCE_WIDTH, source_h=ROI_SOURCE_HEIGHT,
    )

    print(f"  conf>={CONF_THRESHOLD} | height {MIN_BOX_HEIGHT}-{MAX_BOX_HEIGHT}px "
          f"| aspect {MIN_ASPECT_RATIO}-{MAX_ASPECT_RATIO} | motion={USE_MOTION_FILTER}")
    print("  Press Q to quit.\n")

    # ── Background subtractor (Layer 3) ───────────────────────────────────
    bg_sub = create_bg_subtractor() if USE_MOTION_FILTER else None

    # ── Run ───────────────────────────────────────────────────────────────
    run_pipeline(cap, model, rois, excl_zones, bg_sub, fw, fh)   # ← no probe_frame


if __name__ == "__main__":
    main()