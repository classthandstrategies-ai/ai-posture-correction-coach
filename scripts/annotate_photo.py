"""
scripts/annotate_photo.py
-------------------------
Runs the posture coach on ONE photo and saves the annotated result.

Use this to make the screenshots for the presentation and the report, using a
real photo of a team member instead of a drawing.

How to use:
    1. Take a photo of yourself sitting sideways to the camera (one good
       posture, one slouching). Any phone photo works.
    2. Run:
           python scripts/annotate_photo.py my_photo.jpg
       or choose the output name:
           python scripts/annotate_photo.py my_photo.jpg -o good_posture.png

The saved image shows the skeleton, the neck/back/shoulder lines we measure,
the verdict banner, and the measured angles.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2  # noqa: E402

from posture_engine.analysis import analyze  # noqa: E402
from posture_engine.pose import PoseDetector  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="Annotate one photo with the posture result.")
    parser.add_argument("image", help="Path to the photo to check.")
    parser.add_argument("-o", "--output", help="Where to save the result (default: <name>_annotated.png).")
    args = parser.parse_args()

    image = cv2.imread(args.image)
    if image is None:
        raise SystemExit(f"Could not read the image: {args.image}")

    with PoseDetector(static_image_mode=True) as detector:
        landmarks = detector.detect(image)
        result = analyze(landmarks)
        annotated = detector.draw(image, landmarks, result)

    out = args.output or os.path.splitext(args.image)[0] + "_annotated.png"
    cv2.imwrite(out, annotated)

    print(f"Status : {result.status}")
    print(f"Angles : {result.angles}")
    if result.issues:
        print(f"Issues : {', '.join(result.issues)}")
    print(f"Saved  : {out}")
    if landmarks is None:
        print("Note: no person was found. Try better lighting, or stand further back "
              "so your head and shoulders are clearly visible.")


if __name__ == "__main__":
    main()
