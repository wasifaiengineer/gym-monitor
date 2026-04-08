# core/pipeline.py
# The main per-frame processing loop.
# This is your original while-loop split into clean function calls.
# Each step delegates to its own module — no logic lives here.

import time
import cv2
import numpy as np
from typing import Any, Dict, List, Optional

from config.settings import (
    USE_MOTION_FILTER, SAVE_VIDEO, VIDEO_OUTPUT_PATH,
    SHOW_WINDOW, SHOW_EXCLUSION_ZONES,
)
from detection.detector  import detect_persons
from detection.filters   import passes_shape_filter, point_in_exclusion
from detection.motion    import get_motion_mask, box_has_motion
from tracking.roi_tracker import assign_rois
from output.overlay      import (draw_person, draw_equipment_roi,
                                  draw_exclusion_zones, draw_dashboard)
from output.json_writer  import build_snapshot, write_snapshot


def run_pipeline(
    cap:        cv2.VideoCapture,
    model,
    rois:       List[dict],
    excl_zones: List[dict],
    bg_sub:     Optional[cv2.BackgroundSubtractorMOG2],
    fw:         int,
    fh:         int,
) -> None:
    """
    Main loop — mirrors your original while True exactly,
    delegating each block to its module.
    """
    from utils.stream import open_stream
    from config.settings import RTSP_URL, RTSP_USER, RTSP_PASS
    from utils.stream import build_rtsp_url
    rtsp_url = build_rtsp_url(RTSP_URL, RTSP_USER, RTSP_PASS)

    # Optional video writer
    writer = None
    if SAVE_VIDEO:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(VIDEO_OUTPUT_PATH, fourcc, 25, (fw, fh))

    if SHOW_WINDOW:
        cv2.namedWindow("Gym Monitor", cv2.WINDOW_NORMAL)

    fps_actual  = 0.0
    frame_count = 0
    t_start     = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("  Stream lost — reconnecting...")
            cap.release()
            time.sleep(2)
            cap = open_stream(rtsp_url)
            if not cap.isOpened():
                print("  Reconnect failed.")
                break
            print("  Reconnected.")
            continue

        frame_count += 1
        fh_curr = frame.shape[0]

        # ── Layer 3: update motion model ──────────────────────────────────
        motion_mask = None
        if bg_sub is not None:
            motion_mask = get_motion_mask(bg_sub, frame)

        # ── YOLO detection ────────────────────────────────────────────────
        raw_detections = detect_persons(model, frame)

        # ── Filter chain ──────────────────────────────────────────────────
        persons        = []
        filtered_count = 0

        for det in raw_detections:
            x1, y1, x2, y2 = det["bbox"]
            cx, cy = det["cx"], det["cy"]

            # Layer 1 — shape
            if not passes_shape_filter(x1, y1, x2, y2, fh_curr):
                filtered_count += 1
                continue

            # Layer 2 — exclusion zones
            if point_in_exclusion(cx, cy, excl_zones):
                filtered_count += 1
                continue

            # Layer 3 — motion
            if motion_mask is not None and not box_has_motion(motion_mask, x1, y1, x2, y2):
                filtered_count += 1
                continue

            persons.append(det)

        # ── ROI assignment ────────────────────────────────────────────────
        persons, roi_status = assign_rois(persons, rois)

        # ── Counters ──────────────────────────────────────────────────────
        total     = len(persons)
        on_equip  = sum(1 for p in persons if p["on_equipment"])
        wandering = total - on_equip

        # ── FPS ───────────────────────────────────────────────────────────
        elapsed = time.time() - t_start
        if elapsed >= 1.0:
            fps_actual  = frame_count / elapsed
            frame_count = 0
            t_start     = time.time()

        # ── Draw ──────────────────────────────────────────────────────────
        if SHOW_EXCLUSION_ZONES:
            draw_exclusion_zones(frame, excl_zones)

        for roi in rois:
            st = roi_status[roi["id"]]
            draw_equipment_roi(frame, roi, st["occupied"], st["count"])

        for person in persons:
            draw_person(frame, person)

        draw_dashboard(frame, total, on_equip, wandering,
                       roi_status, fps_actual, filtered_count)

        # ── Save JSON output (for frontend / backend) ─────────────────────
        snapshot = build_snapshot(persons, roi_status, rois,
                                  filtered_count, fps_actual)
        write_snapshot(snapshot)

        # ── Optional video save ───────────────────────────────────────────
        if writer:
            writer.write(frame)

        # ── Display ───────────────────────────────────────────────────────
        if SHOW_WINDOW:
            cv2.imshow("Gym Monitor", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    # Cleanup
    cap.release()
    if writer:
        writer.release()
        print(f"  Video saved → {VIDEO_OUTPUT_PATH}")
    if SHOW_WINDOW:
        cv2.destroyAllWindows()
    print("  Done.")
