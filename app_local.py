"""
app_local.py
------------
The LIVE, real-time posture coach you run on the exhibition laptop.

It opens your webcam, draws your skeleton, and turns the banner GREEN when you sit
well and RED with advice when you slouch. This is the impressive booth demo.

Run it (inside the Python 3.12 virtual environment — see docs/06):
    python app_local.py

Handy keys while it runs:
    q  -> quit
    s  -> save the current frame into dataset/raw/ (helps build our dataset)

Why this is a SEPARATE program from the web app:
    A live webcam stream needs to run on the machine that HAS the camera. A
    website on Vercel cannot hold a live video stream, so the web app analyses a
    single photo instead. Both share the exact same posture_engine brain.
"""

import argparse
import csv
import os
import time
from datetime import datetime

import cv2

from posture_engine import config
from posture_engine.analysis import analyze
from posture_engine.pose import PoseDetector

RAW_DIR = os.path.join(os.path.dirname(__file__), "dataset", "raw")
SESSION_LOG = os.path.join(os.path.dirname(__file__), "session_log.csv")


def main():
    parser = argparse.ArgumentParser(description="Real-time posture coach")
    parser.add_argument("--camera", type=int, default=0,
                        help="Webcam index (0 is the built-in camera).")
    parser.add_argument("--log", action="store_true",
                        help="Write one row per second to session_log.csv.")
    args = parser.parse_args()

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise SystemExit(
            f"Could not open camera {args.camera}. Is another app using it?"
        )

    os.makedirs(RAW_DIR, exist_ok=True)
    log_file = open(SESSION_LOG, "a", newline="") if args.log else None
    log_writer = csv.writer(log_file) if log_file else None
    if log_writer and os.stat(SESSION_LOG).st_size == 0:
        log_writer.writerow(["time", "status", "neck_deg", "torso_deg", "shoulder_tilt_deg"])
    last_log = 0.0

    print("Posture coach running. Press 'q' to quit, 's' to save a snapshot.")
    with PoseDetector(static_image_mode=False) as detector:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            # Mirror the image so it feels like a mirror to the user.
            frame = cv2.flip(frame, 1)

            landmarks = detector.detect(frame)
            result = analyze(landmarks)
            annotated = detector.draw(frame, landmarks, result)

            # Log at most once per second so the file stays small.
            if log_writer and time.time() - last_log > 1.0:
                a = result.angles
                log_writer.writerow([
                    datetime.now().isoformat(timespec="seconds"),
                    result.status,
                    a.get("neck_deg", ""),
                    a.get("torso_deg", ""),
                    a.get("shoulder_tilt_deg", ""),
                ])
                log_file.flush()
                last_log = time.time()

            cv2.imshow("AI Posture Correction Coach (press q to quit)", annotated)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("s"):
                name = os.path.join(RAW_DIR, f"snap_{datetime.now():%Y%m%d_%H%M%S}.jpg")
                cv2.imwrite(name, frame)
                print(f"Saved snapshot: {name}")

    cap.release()
    cv2.destroyAllWindows()
    if log_file:
        log_file.close()


if __name__ == "__main__":
    main()
