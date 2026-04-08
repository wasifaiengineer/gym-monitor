# utils/stream.py
# RTSP stream helpers + ROI coordinate scaler

import os
import copy
import cv2
from typing import List


def build_rtsp_url(url: str, user: str, pwd: str) -> str:
    """Embed credentials into the RTSP URL if not already present."""
    if user and pwd and "@" not in url.split("://")[-1]:
        proto, rest = url.split("://", 1)
        return f"{proto}://{user}:{pwd}@{rest}"
    return url


def open_stream(rtsp_url: str) -> cv2.VideoCapture:
    """Open an RTSP (or local) stream with TCP transport."""
    os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"
    return cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)


def get_frame_size(cap: cv2.VideoCapture):
    """
    Return (width, height, probe_frame).
    Falls back to reading one frame if OpenCV reports 0x0.
    Returns (0, 0, None) on failure.
    """
    fw = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    fh = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    probe_frame = None

    if fw == 0 or fh == 0:
        ret, probe_frame = cap.read()
        if ret:
            fh, fw = probe_frame.shape[:2]
        else:
            return 0, 0, None

    return fw, fh, probe_frame


def scale_rois(rois: List[dict], excl_zones: List[dict],
               stream_w: int, stream_h: int,
               source_w: int, source_h: int) -> tuple:
    """
    Scale ROI and exclusion zone coordinates from the resolution they were
    drawn at (source_w x source_h) to the actual stream resolution
    (stream_w x stream_h).

    Returns (scaled_rois, scaled_excl_zones).
    If resolutions match, returns originals unchanged.
    """
    if stream_w == source_w and stream_h == source_h:
        print(f"  ROI scale: stream matches source ({stream_w}x{stream_h}) — no scaling needed.")
        return rois, excl_zones

    sx = stream_w / source_w   # horizontal scale factor
    sy = stream_h / source_h   # vertical scale factor

    print(f"  ROI scale: source={source_w}x{source_h}  stream={stream_w}x{stream_h}")
    print(f"             scale factors  sx={sx:.4f}  sy={sy:.4f}")

    def scale_rect(r: dict) -> dict:
        s = copy.copy(r)
        s["x"] = int(r["x"] * sx)
        s["y"] = int(r["y"] * sy)
        s["w"] = int(r["w"] * sx)
        s["h"] = int(r["h"] * sy)
        return s

    scaled_rois  = [scale_rect(r) for r in rois]
    scaled_excl  = [scale_rect(z) for z in excl_zones]

    # Print summary so you can verify
    print("  Scaled ROIs:")
    for orig, scaled in zip(rois, scaled_rois):
        print(f"    [{orig.get('id','?')}] {orig.get('label','?'):12s}  "
              f"({orig['x']},{orig['y']},{orig['w']},{orig['h']})  ->  "
              f"({scaled['x']},{scaled['y']},{scaled['w']},{scaled['h']})")

    if excl_zones:
        print("  Scaled Exclusion Zones:")
        for orig, scaled in zip(excl_zones, scaled_excl):
            print(f"    [{orig.get('id','?')}] {orig.get('label','?'):12s}  "
                  f"({orig['x']},{orig['y']},{orig['w']},{orig['h']})  ->  "
                  f"({scaled['x']},{scaled['y']},{scaled['w']},{scaled['h']})")

    return scaled_rois, scaled_excl