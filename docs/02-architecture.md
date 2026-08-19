# 02 · Architecture — two apps, one brain

## The big picture

```
                        ┌───────────────────────────┐
                        │      posture_engine/       │  ← the ONE shared "brain"
                        │  (100% Python, no camera,  │     (all the real logic)
                        │   no web — just logic)     │
                        │                            │
                        │  pose.py     geometry.py   │
                        │  analysis.py feedback.py   │
                        │  config.py                 │
                        └───────────▲────────────▲───┘
                                    │            │
              imports the brain     │            │   imports the brain
                        ┌───────────┴──┐      ┌──┴───────────────┐
                        │ app_local.py │      │  webapp/main.py  │
                        │ (desktop)    │      │  (FastAPI server)│
                        │              │      │        ▲         │
                        │ webcam ↔ you │      │        │ HTTP    │
                        └──────────────┘      │   webapp/static/ │
                         real-time video      │  (HTML/CSS/JS)   │
                                              │   1 photo at a   │
                                              │   time in browser│
                                              └──────────────────┘
```

## Why two frontends?
The exhibition needs **two different things**, and they have different rules:

| | Live desktop coach | Web app (Vercel/Railway) |
|---|---|---|
| Input | continuous webcam video | one photo per click |
| Runs where | on our laptop (has a camera) | on a server (no camera) |
| Best for | the wow-factor live demo | a public link reviewers can try |
| File | `app_local.py` | `webapp/` + `api/` |

**Key constraint we designed around:** a website's server code (especially on a
"serverless" host like Vercel) is **short-lived and has no camera**. It wakes up,
answers one request, and sleeps. So it *cannot* hold a live video stream. That's
why live video is a **local** program and the website analyses a **single photo**.

## Why one shared engine?
If we wrote the posture logic twice, the two apps could disagree and we'd fix bugs
twice. Instead, **both import `posture_engine`**, so:
- there is a **single source of truth** for how posture is judged,
- our **unit tests** test that one engine, and
- a teammate can explain "the logic lives *here*" and point to one folder.

## What each part is responsible for

- **`posture_engine/pose.py`** — the only file that uses MediaPipe + OpenCV. Turns
  a picture into named body points and draws the skeleton.
- **`posture_engine/geometry.py`** — plain maths (angles, distances). No AI.
- **`posture_engine/analysis.py`** — the rules that turn angles into GOOD / NEEDS_FIX.
- **`posture_engine/feedback.py`** — friendly wording of the advice.
- **`posture_engine/config.py`** — all the threshold numbers in one place.
- **`app_local.py`** — the webcam loop (capture → analyse → draw → repeat).
- **`webapp/main.py`** — a small web server with one main job: receive a photo,
  call the engine, send back the verdict + annotated image as JSON.
- **`webapp/static/`** — the web page. The **only** JavaScript in the project; it
  just opens the camera and shows the answer. **No posture logic lives here.**

## "Is it really 100% Python?"
All the **thinking** (detecting the body, measuring angles, deciding good/bad) is
Python. The website needs a tiny bit of unavoidable browser code (HTML to show the
page, ~120 lines of JavaScript to open the webcam and send the photo). That glue
does **zero** posture logic — it's the equivalent of the "Open" and "Print"
buttons. We state this openly; see [09 · Viva Q&A](09-viva-qa.md).

## Data flow of one web request
1. Browser takes a photo → base64 text.
2. `POST /api/analyze` sends it to `webapp/main.py`.
3. Server decodes it to an OpenCV image.
4. `PoseDetector.detect()` → 33 landmarks.
5. `analyze()` → angles + GOOD/NEEDS_FIX + advice.
6. `PoseDetector.draw()` → an annotated image.
7. Server replies with JSON (verdict + annotated image).
8. Browser shows it.
