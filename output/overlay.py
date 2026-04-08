# output/overlay.py
# All cv2 drawing helpers — extracted verbatim from original code.
# draw_person / draw_equipment_roi / draw_exclusion_zones / draw_dashboard

import cv2
import numpy as np
from typing import List, Dict, Any
from config.settings import (
    COLOR_OCCUPIED, COLOR_FREE,
    COLOR_PERSON_ROI, COLOR_PERSON_FREE,
    COLOR_EXCLUSION, SHOW_EXCLUSION_ZONES,
)


def draw_person(frame: np.ndarray, person: Dict[str, Any]) -> None:
    x1, y1, x2, y2 = person["bbox"]
    color = COLOR_PERSON_ROI if person["on_equipment"] else COLOR_PERSON_FREE
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
    lbl = f"{'On:' + person['equipment_label'][:10] if person['on_equipment'] else 'Walking'} {person['conf']:.2f}"
    (tw, th), _ = cv2.getTextSize(lbl, cv2.FONT_HERSHEY_SIMPLEX, 0.44, 1)
    cv2.rectangle(frame, (x1, y1 - th - 6), (x1 + tw + 6, y1), color, -1)
    cv2.putText(frame, lbl, (x1 + 3, y1 - 3),
                cv2.FONT_HERSHEY_SIMPLEX, 0.44, (0, 0, 0), 1, cv2.LINE_AA)


def draw_equipment_roi(frame: np.ndarray, roi: dict, occupied: bool, count: int) -> None:
    rx, ry, rw, rh = roi["x"], roi["y"], roi["w"], roi["h"]
    label = roi["label"]

    if occupied:
        color = COLOR_OCCUPIED
        for g in range(4, 0, -1):
            e = g * 5
            glow = frame.copy()
            cv2.rectangle(glow, (rx - e, ry - e), (rx + rw + e, ry + rh + e), color, 2)
            cv2.addWeighted(glow, 0.08, frame, 0.92, 0, frame)
        ov = frame.copy()
        cv2.rectangle(ov, (rx, ry), (rx + rw, ry + rh), color, -1)
        cv2.addWeighted(ov, 0.18, frame, 0.82, 0, frame)
        cv2.rectangle(frame, (rx, ry), (rx + rw, ry + rh), color, 2)
        badge = f"OCCUPIED ({count})"
    else:
        color = COLOR_FREE
        d = 12
        for i in range(0, rw, d * 2):
            cv2.line(frame, (rx + i, ry), (min(rx + i + d, rx + rw), ry), color, 1)
            cv2.line(frame, (rx + i, ry + rh), (min(rx + i + d, rx + rw), ry + rh), color, 1)
        for i in range(0, rh, d * 2):
            cv2.line(frame, (rx, ry + i), (rx, min(ry + i + d, ry + rh)), color, 1)
            cv2.line(frame, (rx + rw, ry + i), (rx + rw, min(ry + i + d, ry + rh)), color, 1)
        badge = "FREE"

    (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
    cv2.rectangle(frame, (rx, ry - th - 8), (rx + tw + 8, ry), color, -1)
    cv2.putText(frame, label, (rx + 4, ry - 4),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                (0, 0, 0) if occupied else (200, 200, 200), 1, cv2.LINE_AA)

    (bw, bh), _ = cv2.getTextSize(badge, cv2.FONT_HERSHEY_SIMPLEX, 0.48, 1)
    bx, by = rx, ry + rh + 4
    cv2.rectangle(frame, (bx, by), (bx + bw + 8, by + bh + 8), color, -1)
    cv2.putText(frame, badge, (bx + 4, by + bh + 2),
                cv2.FONT_HERSHEY_SIMPLEX, 0.48,
                (0, 0, 0) if occupied else (180, 180, 180), 1, cv2.LINE_AA)


def draw_exclusion_zones(frame: np.ndarray, exclusion_zones: List[dict]) -> None:
    for zone in exclusion_zones:
        ex, ey, ew, eh = zone["x"], zone["y"], zone["w"], zone["h"]
        ov = frame.copy()
        cv2.rectangle(ov, (ex, ey), (ex + ew, ey + eh), COLOR_EXCLUSION, -1)
        cv2.addWeighted(ov, 0.25, frame, 0.75, 0, frame)
        cv2.rectangle(frame, (ex, ey), (ex + ew, ey + eh), COLOR_EXCLUSION, 1)
        cv2.putText(frame, "EXCL", (ex + 4, ey + 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, COLOR_EXCLUSION, 1, cv2.LINE_AA)


def draw_dashboard(
    frame: np.ndarray,
    total: int,
    on_equip: int,
    wandering: int,
    roi_status: Dict[str, Dict[str, Any]],
    fps: float,
    filtered: int,
) -> None:
    occ  = sum(1 for v in roi_status.values() if v["occupied"])
    free = len(roi_status) - occ

    lines = [
        (f"People in gym   : {total}",    (0, 220, 255)),
        (f"On equipment    : {on_equip}",  (0, 220,  80)),
        (f"Wandering/floor : {wandering}", (255, 165,   0)),
        (f"Filtered (FP)   : {filtered}",  (120, 120, 120)),
        (f"Live FPS        : {fps:.1f}",   (160, 160, 160)),
    ]

    pw = 265
    ph = 62 + len(lines) * 20 + len(roi_status) * 22 + 40
    px, py = 10, 10

    ov = frame.copy()
    cv2.rectangle(ov, (px, py), (px + pw, py + ph), (20, 20, 20), -1)
    cv2.addWeighted(ov, 0.75, frame, 0.25, 0, frame)
    cv2.rectangle(frame, (px, py), (px + pw, py + ph), (80, 80, 80), 1)

    cv2.putText(frame, "GYM MONITOR", (px + 8, py + 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.line(frame, (px + 8, py + 26), (px + pw - 8, py + 26), (80, 80, 80), 1)

    for i, (txt, col) in enumerate(lines):
        cv2.putText(frame, txt, (px + 8, py + 46 + i * 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.46, col, 1, cv2.LINE_AA)

    dy = py + 46 + len(lines) * 20 + 4
    cv2.line(frame, (px + 8, dy), (px + pw - 8, dy), (80, 80, 80), 1)
    cv2.putText(frame, "Equipment Status:", (px + 8, dy + 16),
                cv2.FONT_HERSHEY_SIMPLEX, 0.46, (200, 200, 200), 1, cv2.LINE_AA)

    for i, (roi_id, st) in enumerate(roi_status.items()):
        col  = COLOR_OCCUPIED if st["occupied"] else COLOR_FREE
        ddyy = dy + 32 + i * 22
        cv2.circle(frame, (px + 14, ddyy - 4), 5, col, -1)
        txt = f"{st['label'][:18]}: {'OCCUPIED' if st['occupied'] else 'free'}"
        if st["occupied"]:
            txt += f" ({st['count']})"
        cv2.putText(frame, txt, (px + 26, ddyy),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42,
                    (255, 255, 255) if st["occupied"] else (130, 130, 130), 1, cv2.LINE_AA)

    cv2.putText(frame, f"Equip: {occ} occupied / {free} free",
                (px + 8, py + ph - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.44, (180, 180, 180), 1, cv2.LINE_AA)
