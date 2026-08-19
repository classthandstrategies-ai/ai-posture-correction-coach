"""
posture_engine
==============
The shared "brain" of the AI Posture Correction Coach.

Both frontends import from here so there is ONE source of truth:
  * app_local.py     -> the real-time webcam coach (exhibition demo)
  * webapp/main.py   -> the Vercel photo-analysis web app

Modules
-------
  geometry.py  : plain maths on points (no AI).
  config.py    : thresholds + labels (can be calibrated from our dataset).
  analysis.py  : the posture rules -> GOOD / NEEDS_FIX.
  feedback.py  : issue codes -> friendly coaching text.
  pose.py      : the only file that uses MediaPipe + OpenCV.

Note: importing ``analysis``/``geometry``/``config``/``feedback`` does NOT pull
in MediaPipe, so they can be unit-tested on any Python.
"""

from . import analysis, config, feedback, geometry  # noqa: F401

__all__ = ["analysis", "config", "feedback", "geometry"]
__version__ = "1.0.0"
