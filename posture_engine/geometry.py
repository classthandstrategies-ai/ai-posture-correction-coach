"""
geometry.py
-----------
Pure geometry helpers used to measure posture from body key-points.

There is NO artificial-intelligence code in this file. It only does school-level
maths (Pythagoras + trigonometry) on (x, y) points. We keep it separate so that a
3rd-semester student can read it, test it, and explain every single line.

All points are (x, y) pairs in *pixel* coordinates:
    - x grows to the RIGHT
    - y grows DOWNWARD  (this is how images work: row 0 is the top row)

Because y grows downward, a point that is "higher up" in the picture has a
*smaller* y value. We take care of that below.
"""

import math
from typing import Sequence

Point = Sequence[float]  # anything like (x, y)


def distance(a: Point, b: Point) -> float:
    """Straight-line (Euclidean) distance between two points.

    This is just Pythagoras: sqrt(dx^2 + dy^2).
    """
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return math.hypot(dx, dy)


def angle_three_points(a: Point, b: Point, c: Point) -> float:
    """Angle (in degrees) at corner ``b`` inside the triangle a-b-c.

    Example: if a = elbow, b = shoulder, c = hip, this returns how "open" the
    shoulder joint is. We use the dot-product formula:

        cos(theta) = (BA . BC) / (|BA| * |BC|)
    """
    bax = a[0] - b[0]
    bay = a[1] - b[1]
    bcx = c[0] - b[0]
    bcy = c[1] - b[1]

    dot = bax * bcx + bay * bcy
    mag = math.hypot(bax, bay) * math.hypot(bcx, bcy)
    if mag == 0:
        return 0.0
    # Clamp to [-1, 1] so tiny floating-point errors don't crash acos().
    cos_theta = max(-1.0, min(1.0, dot / mag))
    return math.degrees(math.acos(cos_theta))


def deviation_from_vertical(lower: Point, upper: Point) -> float:
    """How many degrees the line ``lower -> upper`` leans away from straight-up.

    0 degrees  = ``upper`` is directly above ``lower`` (perfectly vertical).
    90 degrees = the line is flat/horizontal.

    We use this for the NECK and the BACK (torso). A healthy upright back is
    close to vertical, so the deviation is small.
    """
    dx = upper[0] - lower[0]
    # "upper" is higher in the picture, so its y is smaller. (lower.y - upper.y)
    # is therefore a positive "height", which is the true upward direction.
    dy_up = lower[1] - upper[1]
    return abs(math.degrees(math.atan2(dx, dy_up)))


def deviation_from_horizontal(left: Point, right: Point) -> float:
    """How many degrees the line between two points tilts away from flat/level.

    0 degrees = both points at the same height (shoulders are level).
    90 degrees = the points are stacked vertically.
    We use this to detect UNEVEN SHOULDERS.

    We take the absolute value of both the horizontal and vertical gaps, so the
    answer is always between 0 and 90 and does NOT depend on which point we call
    "left". (When you face the camera, MediaPipe's "left" shoulder is actually on
    the right side of the image — without the abs() the angle would wrongly jump
    to ~180 degrees.)
    """
    dx = abs(right[0] - left[0])
    dy = abs(right[1] - left[1])
    return math.degrees(math.atan2(dy, dx))


def midpoint(a: Point, b: Point) -> tuple:
    """The point exactly halfway between ``a`` and ``b``."""
    return ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
