# 🧍 AI Posture Correction Coach

> A computer-vision app that watches your sitting posture through a camera and
> tells you—in real time—when to sit up straight, pull your chin back, or level
> your shoulders. Built for **Project Exhibition‑I (DSN2098)**.

### 🔗 Live demo: **https://ai-posture-coach-production.up.railway.app**
### 💻 Source: **https://github.com/classthandstrategies-ai/ai-posture-correction-coach**

**100% Python logic.** No posture rules live in the browser — the web page only
takes a photo and shows the answer that Python worked out.

---

## What it does

| | |
|---|---|
| 📷 **Sees you** | Google's pre-trained **MediaPipe Pose** model finds 33 points on your body (shoulders, hips, ears…). |
| 📐 **Measures you** | Plain trigonometry measures how far your **neck** and **back** lean from straight-up, and whether your **shoulders** are level. |
| ✅ **Coaches you** | If an angle leaves the healthy range, it turns **red** and tells you exactly how to fix it. |

## Two ways to run it (one shared brain)

Both frontends import the same [`posture_engine/`](posture_engine/) package, so the
posture logic is written **once**.

1. **Live desktop coach** — [`app_local.py`](app_local.py). Opens your webcam and
   gives real-time feedback. *This is the exhibition-booth demo.*
2. **Web app** (deployed to Vercel) — [`webapp/`](webapp/). Take/upload a **photo**
   and get an instant verdict. *This is the public link anyone can try.*

> **Why two?** A website on Vercel can't hold a live webcam stream (serverless
> functions are short-lived and have no camera). Live video must run on the
> machine that *has* the camera. See [docs/02-architecture.md](docs/02-architecture.md).

---

## Quick start (5 minutes)

MediaPipe needs **Python 3.12** (it does not run on 3.13/3.14 yet).

```bash
# 1. create a Python 3.12 virtual environment
python3.12 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate

# 2a. to run the LIVE desktop coach:
pip install -r requirements-local.txt
python app_local.py                  # press 'q' to quit

# 2b. OR to run the WEB app locally:
pip install -r requirements.txt
uvicorn webapp.main:app --reload     # open http://127.0.0.1:8000
```

Full, screenshot-level instructions: [docs/06-setup-and-run-sop.md](docs/06-setup-and-run-sop.md).

---

## Documentation (written for a 3rd-semester student)

Every concept is defined from scratch, so anyone on the team can defend it in the viva.

| Doc | What's inside |
|---|---|
| [00 · Project overview](docs/00-project-overview.md) | The one-page pitch. |
| [01 · Concepts explained](docs/01-concepts-explained.md) | AI → ML → Deep Learning → Computer Vision → pixels → landmarks → angles. |
| [02 · Architecture](docs/02-architecture.md) | How the two apps share one Python engine. |
| [03 · How it works (pipeline)](docs/03-pipeline-how-it-works.md) | Camera → OpenCV → MediaPipe → angles → rules → feedback. |
| [04 · Dataset SOP](docs/04-dataset-sop.md) | How we collect and label **our own** photos. |
| [05 · Posture rules & math](docs/05-posture-rules-and-math.md) | The exact angles, formulas and thresholds. |
| [06 · Setup & run SOP](docs/06-setup-and-run-sop.md) | Step-by-step install and run. |
| [07 · Deployment SOP](docs/07-deployment-vercel-sop.md) | Publishing to Vercel (+ Railway fallback). |
| [08 · Team tasks](docs/08-team-tasks.md) | Who built what (5-person split). |
| [09 · Viva Q&A](docs/09-viva-qa.md) | Likely reviewer questions with answers. |
| [10 · Project diary](docs/10-project-diary.md) | Weekly progress log. |
| [11 · Evaluation & metrics](docs/11-evaluation-and-metrics.md) | Accuracy on our dataset. |

---

## The team

| # | Member | Owns | Explains |
|---|---|---|---|
| 1 | *(add name)* | CV / Pose engine | OpenCV, MediaPipe, landmarks |
| 2 | *(add name)* | Posture math & rules | angles, classification |
| 3 | *(add name)* | Dataset & evaluation | data collection, accuracy |
| 4 | *(add name)* | Web app & Vercel deploy | client–server, serverless |
| 5 | *(add name)* | Live app + docs / PM | end-to-end pipeline |

See [docs/08-team-tasks.md](docs/08-team-tasks.md) for the detailed split.

## Tech stack

Python · [MediaPipe](https://developers.google.com/mediapipe) (pose model) ·
[OpenCV](https://opencv.org/) · [FastAPI](https://fastapi.tiangolo.com/) ·
Vercel · a small custom dataset collected by the team.

## Live deployment

The web app is deployed on **Railway** (Docker) at
<https://ai-posture-coach-production.up.railway.app>.

> We first tried **Vercel** (the original plan) but its serverless Python runtime
> has a **500 MB function-size limit**, and MediaPipe + OpenCV together weigh
> **~1.5 GB** — so a Docker host is the correct home for a computer-vision app.
> The full story and steps are in [docs/07](docs/07-deployment-vercel-sop.md).

## License

[MIT](LICENSE). The bundled `pose_landmarker_lite.task` model is © Google, released
under Apache-2.0.
