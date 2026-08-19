"""
scripts/extract_landmarks.py
----------------------------
Step 1 of our dataset pipeline.

Reads every labelled photo listed in dataset/labels.csv, runs the posture engine
on it, and writes the measured angles + predicted verdict into
dataset/processed/landmarks.csv.

That processed file is then used by:
    calibrate_thresholds.py  (to tune the "healthy range" numbers)
    evaluate.py              (to measure how accurate our rules are)

Run (inside the Python 3.12 venv):
    python scripts/extract_landmarks.py
"""

import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2  # noqa: E402

from posture_engine.analysis import analyze  # noqa: E402
from posture_engine.pose import PoseDetector  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABELS = os.path.join(ROOT, "dataset", "labels.csv")
RAW_DIR = os.path.join(ROOT, "dataset", "raw")
OUT = os.path.join(ROOT, "dataset", "processed", "landmarks.csv")

COLUMNS = ["filename", "label", "detected", "side_used",
           "neck_deg", "torso_deg", "shoulder_tilt_deg", "predicted_status"]


def main():
    if not os.path.exists(LABELS):
        raise SystemExit(f"Missing {LABELS}. See dataset/README.md for the format.")

    with open(LABELS, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r.get("filename")]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    written = 0
    with PoseDetector(static_image_mode=True) as detector, \
            open(OUT, "w", newline="", encoding="utf-8") as out_f:
        writer = csv.DictWriter(out_f, fieldnames=COLUMNS)
        writer.writeheader()

        for row in rows:
            path = os.path.join(RAW_DIR, row["filename"])
            image = cv2.imread(path)
            if image is None:
                print(f"  [skip] cannot read {row['filename']}")
                continue

            landmarks = detector.detect(image)
            result = analyze(landmarks)
            a = result.angles
            writer.writerow({
                "filename": row["filename"],
                "label": row["label"].strip(),
                "detected": landmarks is not None,
                "side_used": result.side_used or "",
                "neck_deg": a.get("neck_deg", ""),
                "torso_deg": a.get("torso_deg", ""),
                "shoulder_tilt_deg": a.get("shoulder_tilt_deg", ""),
                "predicted_status": result.status,
            })
            written += 1
            print(f"  {row['filename']}: label={row['label']} -> {result.status} {a}")

    print(f"\nWrote {written} rows to {OUT}")


if __name__ == "__main__":
    main()
