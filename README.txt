================================================================================
  GYM MONITOR — README (UPDATED)
  Real-time People Counter + Equipment Occupancy Tracker
================================================================================

WHAT IT DOES
------------
  - Connects to an RTSP camera stream
  - Detects people using a custom YOLO model
  - Filters out false positives using 3 layers:
      Layer 1 — Shape/geometry filter (height, aspect ratio, position)
      Layer 2 — Exclusion zones (areas that never have people)
      Layer 3 — Motion filter (MOG2 — ignores static objects)

  - Tracks which gym equipment is occupied vs free (using ROI zones)

  - Writes TWO types of outputs:
      1. Latest snapshot → output/latest.json (updated every second)
      2. History logs   → output/history/*.json (timestamped logs)

  - Prints confirmation in console on every JSON write (debug visibility)

  - Shows live annotated video window (optional)


--------------------------------------------------------------------------------
NEW UPDATES (IMPORTANT)
--------------------------------------------------------------------------------

   JSON history logging added
     → Every write is also stored as a timestamped file

   Console logging added
     → You will see confirmation like:
        [INFO] JSON written → output/latest.json

   Clean output structure
     → latest.json for real-time use
     → history/ for debugging & analytics

   New config variable:
     JSON_HISTORY_DIR added in settings.py


--------------------------------------------------------------------------------
FOLDER STRUCTURE
--------------------------------------------------------------------------------

  gym_monitor/
  ├── main.py
  ├── requirements.txt
  │
  ├── config/
  │   ├── settings.py           ← ALL config (UPDATED)
  │   └── rois.json
  │
  ├── detection/
  │   ├── detector.py
  │   ├── filters.py
  │   └── motion.py
  │
  ├── tracking/
  │   └── roi_tracker.py
  │
  ├── output/
  │   ├── overlay.py
  │   ├── json_writer.py        ← UPDATED (history + logging)
  │   ├── latest.json           ← real-time snapshot
  │   └── history/              ← NEW (auto-created)
  │        ├── 20260101_101500.json
  │        ├── 20260101_101501.json
  │        └── ...
  │
  ├── utils/
  │   └── stream.py
  │
  └── core/
      └── pipeline.py


--------------------------------------------------------------------------------
SETUP
--------------------------------------------------------------------------------

  Step 1 — Install dependencies
  ------------------------------
    pip install -r requirements.txt


  Step 2 — Add YOLO model
  ------------------------
    gym_monitor/model/best.pt

    OR update path in settings.py


  Step 3 — Configure settings
  ----------------------------
    Open config/settings.py:

      RTSP_URL   = "rtsp://your-camera"
      RTSP_USER  = "username"
      RTSP_PASS  = "password"
      MODEL_PATH = "path/to/best.pt"

    NEW IMPORTANT PATHS:

      OUTPUT_JSON_PATH = "output/latest.json"
      JSON_HISTORY_DIR = "output/history"

    Other tuning parameters remain same.


  Step 4 — Configure ROI zones
  ----------------------------
    Edit config/rois.json for equipment + exclusion zones


--------------------------------------------------------------------------------
RUNNING
--------------------------------------------------------------------------------

    cd gym_monitor
    python main.py

    Press Q to quit.

    Headless mode:
      → SHOW_WINDOW = False


--------------------------------------------------------------------------------
OUTPUT FILES
--------------------------------------------------------------------------------

  1. REAL-TIME FILE
  ------------------
    output/latest.json

    → Always contains latest frame data
    → Used by frontend/backend


  2. HISTORY FILES (NEW)
  ----------------------
    output/history/

    → Stores timestamped logs like:
        20260406_103015.json

    → Useful for:
        - Debugging
        - Analytics
        - Replay
        - Model evaluation


--------------------------------------------------------------------------------
JSON STRUCTURE (SAME)
--------------------------------------------------------------------------------

  {
    "timestamp": "...",
    "fps": 24.3,

    "summary": {
      "total_people": 7,
      "on_equipment": 5,
      "wandering": 2,
      "filtered_false_positives": 3,
      "equipment_occupied": 4,
      "equipment_free": 1
    },

    "people": [...],

    "equipment": {...}
  }


--------------------------------------------------------------------------------
CONSOLE OUTPUT (NEW)
--------------------------------------------------------------------------------

  On every write you will see:

    [INFO] JSON written → output/latest.json
    [INFO] History saved → output/history/20260406_103015.json


--------------------------------------------------------------------------------
HOW TO USE DATA
--------------------------------------------------------------------------------

  Backend (Python):
    import json
    data = json.load(open("output/latest.json"))

  Frontend:
    Poll latest.json every second

  Analytics:
    Use history/ folder for batch processing


--------------------------------------------------------------------------------
TROUBLESHOOTING
--------------------------------------------------------------------------------

  JSON not saving?
    → Check OUTPUT_JSON_PATH and JSON_HISTORY_DIR

  History not created?
    → Ensure folder permissions OR it auto-creates

  Too many files?
    → You may later add cleanup logic (cron or retention)


--------------------------------------------------------------------------------
REQUIREMENTS
--------------------------------------------------------------------------------

  Python         3.8+
  ultralytics    8.0+
  opencv-python  4.5+
  numpy          1.21+

================================================================================