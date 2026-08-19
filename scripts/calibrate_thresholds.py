"""
scripts/calibrate_thresholds.py
-------------------------------
Step 2 (optional) of our dataset pipeline: TUNE the thresholds using our own data.

Idea in plain words:
  * Look at all the photos WE labelled as "good".
  * Measure the spread of each angle in those good photos.
  * Set the "healthy limit" a little above the worst good example, so that real
    good posture passes but clearly-bad posture fails.

We use (mean + 2 * standard-deviation) as the limit — a common, easy-to-explain
rule that covers about 95% of the good samples.

The result is written to posture_engine/thresholds.json, which the engine loads
automatically. Delete that file to go back to the built-in defaults.

Run:
    python scripts/extract_landmarks.py    # first
    python scripts/calibrate_thresholds.py # then this
"""

import csv
import json
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from posture_engine import config  # noqa: E402

PROCESSED = os.path.join(ROOT, "dataset", "processed", "landmarks.csv")
OUT = os.path.join(ROOT, "posture_engine", "thresholds.json")

# Which measured column feeds which threshold.
ANGLE_TO_THRESHOLD = {
    "neck_deg": "neck_max_deg",
    "torso_deg": "torso_max_deg",
    "shoulder_tilt_deg": "shoulder_tilt_max_deg",
}


def _floats(rows, column):
    values = []
    for r in rows:
        v = r.get(column, "")
        if v not in ("", None):
            try:
                values.append(float(v))
            except ValueError:
                pass
    return values


def main():
    if not os.path.exists(PROCESSED):
        raise SystemExit("Run scripts/extract_landmarks.py first.")

    with open(PROCESSED, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    good_rows = [r for r in rows if r.get("label", "").strip().lower() == "good"
                 and r.get("detected", "").lower() == "true"]
    if len(good_rows) < 3:
        raise SystemExit(
            f"Need at least 3 detected 'good' samples to calibrate; found {len(good_rows)}. "
            "Add more good photos to the dataset."
        )

    thresholds = dict(config.DEFAULT_THRESHOLDS)
    print(f"Calibrating from {len(good_rows)} good samples:\n")
    for angle_col, thr_key in ANGLE_TO_THRESHOLD.items():
        vals = _floats(good_rows, angle_col)
        if len(vals) < 3:
            print(f"  {thr_key}: not enough data, keeping default {thresholds[thr_key]}")
            continue
        mean = statistics.fmean(vals)
        std = statistics.pstdev(vals)
        limit = round(mean + 2 * std, 1)
        thresholds[thr_key] = limit
        print(f"  {thr_key}: mean={mean:.1f} std={std:.1f} -> limit {limit}")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(thresholds, f, indent=2)
    print(f"\nSaved calibrated thresholds to {OUT}")


if __name__ == "__main__":
    main()
