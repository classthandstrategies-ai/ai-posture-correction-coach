"""
scripts/run_pipeline.py
-----------------------
Runs the whole dataset pipeline in the right order, in one go:

    1) extract_landmarks.py     (measure angles for every labelled photo)
    2) calibrate_thresholds.py  (tune the good/bad limits from our own photos)
    3) evaluate.py              (report accuracy + confusion matrix -> docs/11)

HOW TO CONNECT OUR OWN DATASET (do this later):
    1. Put your photos in   dataset/raw/
    2. List them in         dataset/labels.csv   as   filename,label
       (labels: good, forward_head, slouch, uneven_shoulders)
    3. Run:                 python scripts/run_pipeline.py

The calibrated limits are saved to posture_engine/thresholds.json, which the app
loads automatically. That file IS the link between the dataset and the app.
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ["extract_landmarks.py", "calibrate_thresholds.py", "evaluate.py"]


def main():
    for step in STEPS:
        print(f"\n=== Running {step} ===")
        result = subprocess.run([sys.executable, os.path.join(HERE, step)])
        if result.returncode != 0:
            print(f"\nStopped: {step} failed. Fix the message above and re-run.")
            sys.exit(result.returncode)
    print("\nDone. The app now uses the limits calibrated from your dataset.")


if __name__ == "__main__":
    main()
