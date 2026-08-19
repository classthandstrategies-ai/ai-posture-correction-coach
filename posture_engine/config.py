"""
config.py
---------
All the "magic numbers" (thresholds) that decide when a posture is GOOD or
NEEDS-FIX live here in ONE place. Keeping them together means:

  * anyone can tune the app without touching the logic, and
  * we can CALIBRATE them from our own dataset (see scripts/calibrate_thresholds.py)
    and drop the result into ``thresholds.json`` without editing code.

Every angle is measured in DEGREES. See docs/05-posture-rules-and-math.md for a
picture of what each angle means.
"""

import json
import os

# ---- Names of the body key-points we care about -------------------------------
# MediaPipe gives us 33 points; we only use these few for posture.
LANDMARK_NAMES = [
    "nose",
    "left_ear", "right_ear",
    "left_shoulder", "right_shoulder",
    "left_hip", "right_hip",
    "left_knee", "right_knee",
]

# ---- Default thresholds (used if no calibrated thresholds.json is present) -----
DEFAULT_THRESHOLDS = {
    # Neck: line from shoulder up to the ear. A big lean = "forward head" / phone neck.
    "neck_max_deg": 40.0,
    # Torso/back: line from hip up to the shoulder. A big lean = slouching.
    "torso_max_deg": 12.0,
    # Shoulders: how far the shoulder line tilts from level. Big tilt = uneven shoulders.
    "shoulder_tilt_max_deg": 7.0,
    # A key-point below this visibility (0..1) is treated as "not reliably seen".
    "min_visibility": 0.5,
}

# ---- Human-friendly labels for each posture class -----------------------------
STATUS_GOOD = "GOOD"
STATUS_NEEDS_FIX = "NEEDS_FIX"
STATUS_NO_PERSON = "NO_PERSON"

# ---- Issue codes (one per possible problem) -----------------------------------
ISSUE_FORWARD_HEAD = "forward_head"
ISSUE_SLOUCH = "slouch"
ISSUE_UNEVEN_SHOULDERS = "uneven_shoulders"


_THRESHOLDS_FILE = os.path.join(os.path.dirname(__file__), "thresholds.json")


def load_thresholds() -> dict:
    """Return the active thresholds.

    If ``posture_engine/thresholds.json`` exists (created by our calibration
    script from the team's own dataset), those values win. Otherwise we fall
    back to the sensible defaults above.
    """
    thresholds = dict(DEFAULT_THRESHOLDS)
    if os.path.exists(_THRESHOLDS_FILE):
        try:
            with open(_THRESHOLDS_FILE, "r", encoding="utf-8") as f:
                thresholds.update(json.load(f))
        except (OSError, json.JSONDecodeError):
            # If the file is broken, we quietly keep the defaults so the app
            # never crashes during a live demo.
            pass
    return thresholds
