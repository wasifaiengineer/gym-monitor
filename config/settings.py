# config/settings.py

# ── Stream ───────────────────────────────────────────────────────────────────
RTSP_URL  = "rtsp://50.196.41.69:7001/024630e0-cdbc-b18b-db81-5b23462d0ece?stream=1"
RTSP_USER = "apiuser"
RTSP_PASS = "curly15Liz@rd"

# ── ROI source resolution ─────────────────────────────────────────────────────
# Set to the resolution of the frame when you drew/recorded the ROI coordinates.
# Current stream is 640x480, and ROI coords were drawn at 640x480 — so no
# scaling will be applied (scale factors will both be 1.0).
# If you switch to a higher-res stream later, update these two values to 640x480
# and set the new stream URL — scaling will happen automatically.
ROI_SOURCE_WIDTH  = 640    # resolution at which rois.json coordinates were drawn
ROI_SOURCE_HEIGHT = 480

# ── Model ────────────────────────────────────────────────────────────────────
MODEL_PATH         = r"D:\Freelancing\gym_monitor\model\best.pt"
PERSON_CLASS_NAMES = {"person", "human", "athlete"}

# ── Layer 1 Filters (shape / geometry) ───────────────────────────────────────
CONF_THRESHOLD   = 0.55
MIN_BOX_HEIGHT   = 60
MAX_BOX_HEIGHT   = 600
MIN_ASPECT_RATIO = 0.25
MAX_ASPECT_RATIO = 1.2
MAX_VERTICAL_POS = 0.92

# ── Layer 3 Motion Filter (MOG2) ─────────────────────────────────────────────
USE_MOTION_FILTER   = True
MOTION_HISTORY      = 500
MOG2_DETECT_SHADOWS = False
MOTION_FILL_RATIO   = 0.08

# ── Output paths ─────────────────────────────────────────────────────────────
JSON_OUTPUT_PATH    = "output/latest.json"
JSON_HISTORY_DIR    = "output/history"
JSON_WRITE_INTERVAL = 1.0

SAVE_VIDEO          = False
VIDEO_OUTPUT_PATH   = "output/gym_output.mp4"

# ── Display ───────────────────────────────────────────────────────────────────
SHOW_WINDOW          = True
SHOW_EXCLUSION_ZONES = True

# ── Colors (BGR) ──────────────────────────────────────────────────────────────
COLOR_OCCUPIED    = (0,   220,  80)
COLOR_FREE        = (100, 100, 100)
COLOR_PERSON_ROI  = (0,   200, 255)
COLOR_PERSON_FREE = (255, 165,   0)
COLOR_EXCLUSION   = (0,    80, 180)