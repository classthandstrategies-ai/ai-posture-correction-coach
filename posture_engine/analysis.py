"""
analysis.py
-----------
This is the "brain rules" of the coach. It takes the body key-points that
MediaPipe found and decides whether the posture is GOOD or NEEDS-FIX.

Important: this file does NOT know about cameras, MediaPipe, or the web. It only
receives plain (x, y, visibility) numbers. That makes it easy to unit-test with
made-up points (see tests/test_analysis.py) and easy to explain.

Input format (``landmarks``):
    a dict like {"left_shoulder": (x, y, visibility), ...} in PIXEL coordinates.
    Names must match posture_engine.config.LANDMARK_NAMES.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from . import config, feedback, geometry


@dataclass
class PostureResult:
    """A tidy container for everything we decided about one frame/photo."""
    status: str                              # GOOD / NEEDS_FIX / NO_PERSON
    issues: List[str] = field(default_factory=list)     # e.g. ["forward_head"]
    angles: Dict[str, float] = field(default_factory=dict)  # measured angles
    messages: List[Tuple[str, str]] = field(default_factory=list)  # (tag, advice)
    side_used: Optional[str] = None          # "left" or "right"

    @property
    def is_good(self) -> bool:
        return self.status == config.STATUS_GOOD


def _visible(landmarks: dict, name: str, min_vis: float) -> bool:
    """True if we can see this key-point clearly enough to trust it."""
    p = landmarks.get(name)
    return p is not None and len(p) >= 3 and p[2] >= min_vis


def _xy(p) -> Tuple[float, float]:
    """Grab just the (x, y) from a (x, y, visibility) point."""
    return (p[0], p[1])


def _pick_side(landmarks: dict, min_vis: float) -> Optional[str]:
    """Choose the body side (left/right) that the camera sees best.

    For a side-view photo only one side is visible; for a front view both are,
    and we just pick whichever has the clearer shoulder+hip.
    """
    def score(side: str) -> float:
        total = 0.0
        for part in ("ear", "shoulder", "hip"):
            p = landmarks.get(f"{side}_{part}")
            total += p[2] if (p is not None and len(p) >= 3) else 0.0
        return total

    # A side is usable if we can at least see its SHOULDER. When you sit at a
    # desk your hips are usually out of the camera view, so we do NOT require
    # hips here (that was making the app say "no person" even when it saw you).
    left_ok = _visible(landmarks, "left_shoulder", min_vis)
    right_ok = _visible(landmarks, "right_shoulder", min_vis)
    if not left_ok and not right_ok:
        return None
    if left_ok and not right_ok:
        return "left"
    if right_ok and not left_ok:
        return "right"
    return "left" if score("left") >= score("right") else "right"


def analyze(landmarks: Optional[dict], thresholds: Optional[dict] = None) -> PostureResult:
    """Measure posture angles and apply the rules. Returns a PostureResult."""
    if thresholds is None:
        thresholds = config.load_thresholds()
    min_vis = thresholds["min_visibility"]

    # No landmarks at all -> nobody is in front of the camera.
    if not landmarks:
        return PostureResult(
            status=config.STATUS_NO_PERSON,
            messages=[feedback.NO_PERSON_MESSAGE],
        )

    side = _pick_side(landmarks, min_vis)
    if side is None:
        return PostureResult(
            status=config.STATUS_NO_PERSON,
            messages=[feedback.NO_PERSON_MESSAGE],
        )

    shoulder = _xy(landmarks[f"{side}_shoulder"])

    angles: Dict[str, float] = {}
    issues: List[str] = []

    # ---- 1) NECK / forward-head : line from shoulder up to the ear ------------
    ear_key = f"{side}_ear"
    if _visible(landmarks, ear_key, min_vis):
        ear = _xy(landmarks[ear_key])
        neck = geometry.deviation_from_vertical(shoulder, ear)
        angles["neck_deg"] = round(neck, 1)
        if neck > thresholds["neck_max_deg"]:
            issues.append(config.ISSUE_FORWARD_HEAD)

    # ---- 2) TORSO / slouch : line from hip up to the shoulder -----------------
    # Only checked when the hip is actually in view (often not, at a desk).
    hip_key = f"{side}_hip"
    if _visible(landmarks, hip_key, min_vis):
        torso = geometry.deviation_from_vertical(_xy(landmarks[hip_key]), shoulder)
        angles["torso_deg"] = round(torso, 1)
        if torso > thresholds["torso_max_deg"]:
            issues.append(config.ISSUE_SLOUCH)

    # ---- 3) SHOULDER LEVELNESS : need BOTH shoulders visible ------------------
    if _visible(landmarks, "left_shoulder", min_vis) and _visible(landmarks, "right_shoulder", min_vis):
        tilt = geometry.deviation_from_horizontal(
            _xy(landmarks["left_shoulder"]), _xy(landmarks["right_shoulder"])
        )
        angles["shoulder_tilt_deg"] = round(tilt, 1)
        if tilt > thresholds["shoulder_tilt_max_deg"]:
            issues.append(config.ISSUE_UNEVEN_SHOULDERS)

    # We saw a shoulder but couldn't measure a single angle -> not enough to judge.
    if not angles:
        return PostureResult(
            status=config.STATUS_NO_PERSON,
            messages=[feedback.NO_PERSON_MESSAGE],
        )

    status = config.STATUS_GOOD if not issues else config.STATUS_NEEDS_FIX
    messages = feedback.messages_for(issues) if issues else [feedback.GOOD_MESSAGE]

    return PostureResult(
        status=status,
        issues=issues,
        angles=angles,
        messages=messages,
        side_used=side,
    )
