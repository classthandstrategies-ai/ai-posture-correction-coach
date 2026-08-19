"""
Tests for posture_engine/geometry.py

These use tiny made-up points with answers we can work out by hand, so they run
on any Python without a camera or MediaPipe. Run all tests with:  pytest
"""

import math

from posture_engine import geometry


def test_distance_simple_3_4_5():
    # Classic 3-4-5 right triangle -> distance 5.
    assert geometry.distance((0, 0), (3, 4)) == 5.0


def test_angle_three_points_right_angle():
    # Points forming an L: the corner angle should be 90 degrees.
    a = (0, 1)
    b = (0, 0)   # corner
    c = (1, 0)
    assert math.isclose(geometry.angle_three_points(a, b, c), 90.0, abs_tol=1e-6)


def test_angle_three_points_straight_line():
    # A straight line through b -> 180 degrees.
    assert math.isclose(geometry.angle_three_points((-1, 0), (0, 0), (1, 0)), 180.0, abs_tol=1e-6)


def test_deviation_from_vertical_perfect():
    # "upper" is directly above "lower" (smaller y = higher). Deviation = 0.
    lower = (100, 200)
    upper = (100, 100)
    assert math.isclose(geometry.deviation_from_vertical(lower, upper), 0.0, abs_tol=1e-6)


def test_deviation_from_vertical_45():
    # Move the upper point equally right and up -> 45 degrees off vertical.
    lower = (100, 200)
    upper = (150, 150)  # +50 right, 50 up
    assert math.isclose(geometry.deviation_from_vertical(lower, upper), 45.0, abs_tol=1e-6)


def test_deviation_from_horizontal_level():
    # Two shoulders at the same height -> perfectly level -> 0 degrees.
    assert math.isclose(geometry.deviation_from_horizontal((0, 100), (200, 100)), 0.0, abs_tol=1e-6)


def test_deviation_from_horizontal_tilt():
    # Right shoulder 200 across and 200 down -> 45 degree tilt.
    assert math.isclose(geometry.deviation_from_horizontal((0, 0), (200, 200)), 45.0, abs_tol=1e-6)


def test_deviation_from_horizontal_order_independent():
    # Facing the camera, MediaPipe's "left" point can be to the RIGHT in the
    # image. Swapping the two points must give the SAME small tilt, not ~180.
    a = (500, 100)
    b = (100, 110)  # 400 across, 10 down -> a gentle, near-level tilt
    assert math.isclose(
        geometry.deviation_from_horizontal(a, b),
        geometry.deviation_from_horizontal(b, a),
        abs_tol=1e-9,
    )
    assert geometry.deviation_from_horizontal(a, b) < 5.0


def test_midpoint():
    assert geometry.midpoint((0, 0), (10, 20)) == (5.0, 10.0)
