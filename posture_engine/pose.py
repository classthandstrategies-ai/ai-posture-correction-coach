"""
pose.py
-------
The only file that talks to MediaPipe and OpenCV.

What it does:
  1. Takes a camera frame / photo (a NumPy image in BGR colour order).
  2. Asks Google's pre-trained **MediaPipe Pose** model to find 33 body points.
  3. Converts the points we care about into simple pixel coordinates.
  4. Can draw the skeleton + a coloured verdict onto the image.

We do NOT train anything here. MediaPipe is already trained by Google; we just
run it (this step is called "inference"). See docs/01-concepts-explained.md.

We use MediaPipe's classic "Solutions" API (``mediapipe==0.10.x``). It runs on the
CPU and works the same on Windows, macOS and Linux — perfect for a laptop demo
and for a small server. It reports the well-known 33 BlazePose body points.
"""

from typing import Dict, Optional

import cv2
import mediapipe as mp

from . import config

# MediaPipe helpers.
_MP_POSE = mp.solutions.pose
_MP_DRAW = mp.solutions.drawing_utils
_MP_STYLES = mp.solutions.drawing_styles
_L = _MP_POSE.PoseLandmark

# The 33 points are numbered; we only NAME the ones we use for posture.
_LANDMARK_INDEX = {
    "nose": _L.NOSE,
    "left_ear": _L.LEFT_EAR,
    "right_ear": _L.RIGHT_EAR,
    "left_shoulder": _L.LEFT_SHOULDER,
    "right_shoulder": _L.RIGHT_SHOULDER,
    "left_hip": _L.LEFT_HIP,
    "right_hip": _L.RIGHT_HIP,
    "left_knee": _L.LEFT_KNEE,
    "right_knee": _L.RIGHT_KNEE,
}

# Colours in BGR (OpenCV order), not RGB.
_GREEN = (0, 200, 0)
_RED = (0, 0, 255)
_YELLOW = (0, 200, 200)
_WHITE = (255, 255, 255)


class PoseDetector:
    """A thin, friendly wrapper around MediaPipe Pose.

    Use ``static_image_mode=True`` for single photos (the web app) and
    ``False`` for a smooth live video stream (the local app).
    """

    def __init__(self, static_image_mode: bool = False, model_complexity: int = 1):
        self._pose = _MP_POSE.Pose(
            static_image_mode=static_image_mode,
            model_complexity=model_complexity,
            enable_segmentation=False,
            # Lowered from 0.5 so the model still recognises you when only your
            # head and shoulders are in the webcam (typical when sitting close).
            min_detection_confidence=0.3,
            min_tracking_confidence=0.3,
        )

    def detect(self, image_bgr) -> Optional[Dict[str, tuple]]:
        """Find body points in one image.

        Returns a dict {name: (x_pixels, y_pixels, visibility)} plus an internal
        ``_raw`` handle for drawing, or None if no person was found.
        """
        height, width = image_bgr.shape[:2]
        # MediaPipe wants RGB; OpenCV gives us BGR, so we flip the channels.
        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        results = self._pose.process(image_rgb)

        if not results.pose_landmarks:
            return None

        landmarks: Dict[str, tuple] = {}
        for name, idx in _LANDMARK_INDEX.items():
            lm = results.pose_landmarks.landmark[idx]
            # MediaPipe returns x,y as fractions (0..1). Multiply by the image
            # size to get real pixel positions, so our angle maths is correct.
            landmarks[name] = (lm.x * width, lm.y * height, lm.visibility)
        # Keep the raw result so we can draw the full skeleton later.
        landmarks["_raw"] = results.pose_landmarks
        return landmarks

    def draw(self, image_bgr, landmarks, result):
        """Draw the skeleton and a coloured verdict banner onto the image."""
        annotated = image_bgr.copy()

        if result.status == config.STATUS_GOOD:
            colour, headline = _GREEN, "GOOD POSTURE"
        elif result.status == config.STATUS_NEEDS_FIX:
            colour, headline = _RED, "FIX YOUR POSTURE"
        else:
            colour, headline = _YELLOW, "NO PERSON"

        # 1) Full 33-point skeleton via MediaPipe's own helper.
        if landmarks and "_raw" in landmarks:
            _MP_DRAW.draw_landmarks(
                annotated,
                landmarks["_raw"],
                _MP_POSE.POSE_CONNECTIONS,
                landmark_drawing_spec=_MP_STYLES.get_default_pose_landmarks_style(),
            )
            # 2) Highlight the exact lines we MEASURE, in the verdict colour.
            self._draw_measured_lines(annotated, landmarks, result, colour)

        # 3) Verdict banner + short tags.
        cv2.rectangle(annotated, (0, 0), (annotated.shape[1], 40), colour, -1)
        cv2.putText(annotated, headline, (12, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, _WHITE, 2)
        y = 70
        for tag, _advice in result.messages:
            cv2.putText(annotated, f"- {tag}", (12, y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, 2)
            y += 26

        # 4) Measured angles at the bottom (nice for the demo/viva).
        y = annotated.shape[0] - 12
        for key in ("shoulder_tilt_deg", "torso_deg", "neck_deg"):
            if key in result.angles:
                cv2.putText(annotated, f"{key}: {result.angles[key]}",
                            (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, _WHITE, 1)
                y -= 22
        return annotated

    @staticmethod
    def _draw_measured_lines(annotated, landmarks, result, colour):
        """Draw the neck / back / shoulder lines that the rules actually judge."""
        def px(name):
            p = landmarks.get(name)
            return (int(p[0]), int(p[1])) if p else None

        side = result.side_used
        if side:
            shoulder, hip, ear = px(f"{side}_shoulder"), px(f"{side}_hip"), px(f"{side}_ear")
            if shoulder and ear:
                cv2.line(annotated, shoulder, ear, colour, 3)      # neck line
            if shoulder and hip:
                cv2.line(annotated, hip, shoulder, colour, 3)      # back line
        ls, rs = px("left_shoulder"), px("right_shoulder")
        if ls and rs:
            cv2.line(annotated, ls, rs, colour, 3)                 # shoulder line

    def close(self):
        """Release the MediaPipe model. Call this when the program ends."""
        self._pose.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
