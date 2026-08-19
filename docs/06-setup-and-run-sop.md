# 06 · Setup & Run SOP

Follow these steps on any laptop to run the project. Should take ~5–10 minutes.

## 0. Prerequisites
- **Python 3.12** (important — MediaPipe does **not** support 3.13 or 3.14 yet).
  Check with:
  ```bash
  python3.12 --version
  ```
  If missing: download from [python.org](https://www.python.org/downloads/) or
  install with your package manager (`brew install python@3.12` on macOS).
- **Git** (to clone the repo).
- A **webcam** (only for the live desktop app).

> ⚠️ If you run plain `python` and get 3.13/3.14, MediaPipe will fail to install.
> Always create the virtual environment with **`python3.12`**.

## 1. Get the code
```bash
git clone https://github.com/classthandstrategies-ai/ai-posture-correction-coach.git
cd ai-posture-correction-coach
```

## 2. Create a virtual environment (Python 3.12)
```bash
python3.12 -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows (PowerShell)
```
You should see `(.venv)` at the start of your prompt.

## 3A. Run the LIVE desktop coach 🎥
```bash
pip install -r requirements-local.txt
python app_local.py
```
- A window opens showing your webcam with a skeleton and a green/red verdict.
- Keys: **`q`** quit · **`s`** save a snapshot to `dataset/raw/`.
- Options: `python app_local.py --camera 1` (use a different camera) ·
  `python app_local.py --log` (write a per-second CSV to `session_log.csv`).

**Tip:** sit **sideways** to the camera for the best neck/back reading.

## 3B. Run the WEB app 🌐
```bash
pip install -r requirements.txt
uvicorn webapp.main:app --reload
```
Open <http://127.0.0.1:8000> in a browser. Click **Start camera**, then
**Analyze my posture** — or upload a photo.

> The web app uses the same engine but analyses **one photo at a time** (a website
> can't hold a live video stream — see [doc 02](02-architecture.md)).

## 4. Run the tests ✅
```bash
pip install pytest httpx
pytest -q
```
All tests should pass. The geometry/analysis tests need no camera; the API tests
exercise the real MediaPipe path on a blank image.

## 5. (Optional) Build & evaluate the dataset 📊
See [doc 04](04-dataset-sop.md). In short:
```bash
python scripts/extract_landmarks.py
python scripts/calibrate_thresholds.py   # optional
python scripts/evaluate.py
```

## Troubleshooting
| Problem | Fix |
|---|---|
| `No module named mediapipe` after install | You used the wrong Python. Recreate the venv with `python3.12`. |
| MediaPipe won't install | You're on Python 3.13/3.14. Use 3.12. |
| Webcam window is black / won't open | Another app is using the camera, or try `--camera 1`. |
| Mac: "cannot open camera" | Grant camera permission to your terminal in System Settings → Privacy → Camera. |
| `ImportError: libGL.so.1` on a server | Install the system lib (`apt-get install libgl1`). The provided `Dockerfile` already does this. |
