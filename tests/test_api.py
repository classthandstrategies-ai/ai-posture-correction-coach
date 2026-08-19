"""
Tests for the web API (webapp/main.py)

These check the "plumbing": the endpoint accepts an image and returns clean JSON
with the fields the frontend expects. We send a blank image (no real person), so
the expected verdict is NO_PERSON — but the response must still be a valid 200.

Requires: mediapipe, opencv, fastapi, httpx (see requirements.txt).
"""

import base64

import cv2
import numpy as np
from fastapi.testclient import TestClient

from webapp.main import app

client = TestClient(app)


def _blank_image_data_url():
    img = np.full((480, 640, 3), 127, dtype=np.uint8)  # plain grey image
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    b64 = base64.b64encode(buf).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def test_health_ok():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["ok"] is True


def test_analyze_returns_valid_json():
    res = client.post("/api/analyze", json={"image_base64": _blank_image_data_url()})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] in {"GOOD", "NEEDS_FIX", "NO_PERSON"}
    assert "angles" in data
    assert "messages" in data
    assert isinstance(data["messages"], list)


def test_analyze_bad_base64_is_400():
    res = client.post("/api/analyze", json={"image_base64": "not-real-base64!!"})
    assert res.status_code == 400


def test_index_page_served():
    res = client.get("/")
    assert res.status_code == 200
    assert "Posture" in res.text
