"""
Tests for posture_engine/analysis.py

We feed in hand-made body points (no camera needed) and check the verdict. This
proves the *rules* work, independently of MediaPipe.
"""

from posture_engine import config
from posture_engine.analysis import analyze


def good_pose(**overrides):
    """A sensible upright pose. Override individual points per test."""
    pose = {
        "nose": (200, 45, 1.0),
        "left_ear": (120, 55, 1.0), "right_ear": (280, 55, 1.0),
        "left_shoulder": (120, 120, 1.0), "right_shoulder": (280, 120, 1.0),
        "left_hip": (125, 320, 1.0), "right_hip": (275, 320, 1.0),
        "left_knee": (125, 520, 1.0), "right_knee": (275, 520, 1.0),
    }
    pose.update(overrides)
    return pose


def test_good_posture_is_good():
    result = analyze(good_pose())
    assert result.status == config.STATUS_GOOD
    assert result.issues == []
    assert result.is_good


def test_forward_head_detected():
    # Ear pushed well in front of the shoulder -> neck angle too big.
    result = analyze(good_pose(left_ear=(190, 80, 1.0)))
    assert result.status == config.STATUS_NEEDS_FIX
    assert config.ISSUE_FORWARD_HEAD in result.issues


def test_slouch_detected():
    # Whole upper body leaned forward of the hips (ear moved too, so neck stays ok).
    result = analyze(good_pose(
        left_shoulder=(220, 120, 1.0), left_ear=(220, 55, 1.0), left_hip=(120, 320, 1.0),
        right_shoulder=(380, 120, 1.0), right_ear=(380, 55, 1.0), right_hip=(280, 320, 1.0),
    ))
    assert result.status == config.STATUS_NEEDS_FIX
    assert config.ISSUE_SLOUCH in result.issues


def test_uneven_shoulders_detected():
    # Right shoulder much lower than the left -> shoulder line tilted.
    result = analyze(good_pose(right_shoulder=(280, 180, 1.0)))
    assert config.ISSUE_UNEVEN_SHOULDERS in result.issues


def test_person_assessed_even_when_hips_not_visible():
    # Sitting at a desk: hips are off-screen / barely seen, but shoulders and
    # ears are clear. The app must STILL recognise the person and judge the neck
    # and shoulders (it just skips the back check).
    pose = good_pose(left_hip=(125, 320, 0.1), right_hip=(275, 320, 0.1))
    result = analyze(pose)
    assert result.status != config.STATUS_NO_PERSON
    assert "neck_deg" in result.angles
    assert "shoulder_tilt_deg" in result.angles
    assert "torso_deg" not in result.angles  # back skipped because no hips


def test_no_landmarks_is_no_person():
    assert analyze(None).status == config.STATUS_NO_PERSON
    assert analyze({}).status == config.STATUS_NO_PERSON


def test_low_visibility_is_no_person():
    faint = {k: (v[0], v[1], 0.1) for k, v in good_pose().items()}
    assert analyze(faint).status == config.STATUS_NO_PERSON


def test_angles_are_reported():
    result = analyze(good_pose())
    assert "neck_deg" in result.angles
    assert "torso_deg" in result.angles
    assert "shoulder_tilt_deg" in result.angles
