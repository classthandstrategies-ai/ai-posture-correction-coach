"""
webapp/main.py
--------------
The Python web app (public, deployed to Vercel).

Because a website cannot hold a live webcam stream, this app analyses ONE photo
at a time:

    browser takes a photo  ->  POST /api/analyze  ->  Python + MediaPipe  ->
    JSON verdict + an annotated image drawn back on top.

All posture logic lives in ``posture_engine`` — the SAME brain the live desktop
app uses. The browser only captures the photo and shows the answer.

Run it locally (inside the Python 3.12 venv):
    uvicorn webapp.main:app --reload
Then open http://127.0.0.1:8000
"""

import base64
import os
from typing import Optional

import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from posture_engine import config
from posture_engine.analysis import analyze
from posture_engine.pose import PoseDetector

app = FastAPI(title="AI Posture Correction Coach")

_STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

# One detector, created lazily and reused (creating it is a little slow).
_detector: Optional[PoseDetector] = None


def get_detector() -> PoseDetector:
    global _detector
    if _detector is None:
        # static_image_mode=True because each request is a single photo.
        _detector = PoseDetector(static_image_mode=True, model_complexity=1)
    return _detector


class ImagePayload(BaseModel):
    """JSON body: a base64 image string, optionally a full data-URL."""
    image_base64: str


def _decode_image(data: bytes):
    """Turn raw image bytes into an OpenCV BGR image."""
    array = np.frombuffer(data, dtype=np.uint8)
    return cv2.imdecode(array, cv2.IMREAD_COLOR)


def _encode_image(image_bgr) -> str:
    """Turn an OpenCV image into a base64 JPEG data-URL for the browser."""
    ok, buffer = cv2.imencode(".jpg", image_bgr)
    if not ok:
        return ""
    b64 = base64.b64encode(buffer).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def _run(image_bgr):
    """Shared analysis path used by both the JSON and file-upload endpoints."""
    if image_bgr is None:
        return JSONResponse(status_code=400, content={"error": "Could not read the image."})

    detector = get_detector()
    landmarks = detector.detect(image_bgr)
    result = analyze(landmarks)
    annotated = detector.draw(image_bgr, landmarks, result)

    return {
        "status": result.status,
        "is_good": result.is_good,
        "issues": result.issues,
        "angles": result.angles,
        "side_used": result.side_used,
        "messages": [{"tag": t, "advice": a} for t, a in result.messages],
        "annotated_image": _encode_image(annotated),
    }


@app.post("/api/analyze")
def analyze_json(payload: ImagePayload):
    """Analyse a base64 photo sent as JSON (used by the webcam capture button)."""
    raw = payload.image_base64
    if "," in raw:  # strip the "data:image/jpeg;base64," prefix if present
        raw = raw.split(",", 1)[1]
    try:
        data = base64.b64decode(raw)
    except (ValueError, TypeError):
        return JSONResponse(status_code=400, content={"error": "Bad base64 image."})
    return _run(_decode_image(data))


@app.post("/api/analyze-file")
async def analyze_file(image: UploadFile = File(...)):
    """Analyse an uploaded image file (used by the 'choose a photo' button)."""
    data = await image.read()
    return _run(_decode_image(data))


@app.get("/api/health")
def health():
    """Simple check that the server (and thresholds) are alive."""
    return {"ok": True, "thresholds": config.load_thresholds()}


@app.get("/")
def index():
    return FileResponse(os.path.join(_STATIC_DIR, "index.html"))


# Serve style.css / app.js.
app.mount("/static", StaticFiles(directory=_STATIC_DIR), name="static")
