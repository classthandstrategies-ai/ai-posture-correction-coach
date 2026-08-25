# AI Posture Correction Coach

A computer-vision project that checks a person's sitting posture from a camera and
gives feedback such as "sit up straight", "pull your chin back", or "level your
shoulders". Built for **Project Exhibition-I (DSN2098)**.

- Live web app: https://ai-posture-coach-production.up.railway.app
- Source code: https://github.com/classthandstrategies-ai/ai-posture-correction-coach

The whole program is written in Python. The web page only takes the photo and
shows the answer; all the posture checking happens in Python.

## What it does

1. Uses Google's pre-trained **MediaPipe Pose** model to find 33 points on the
   body (shoulders, hips, ears and so on).
2. Uses basic trigonometry to measure how far the neck and back lean from
   vertical, and whether the shoulders are level.
3. If an angle is outside the normal range, it flags the problem and shows a
   short suggestion.

## Two ways to run it

Both share the same Python code in [`posture_engine/`](posture_engine/), so the
posture logic is written only once.

1. **Desktop app** — [`app_local.py`](app_local.py). Opens the webcam and gives
   live feedback. This is the version we demonstrate at the exhibition.
2. **Web app** — [`webapp/`](webapp/). Take or upload one photo and get a result.
   This is the public link.

We built two versions because a website cannot keep a live webcam stream running
on the server. Live video has to run on the computer that has the camera, while
the website works on single photos. This is explained in
[docs/02-architecture.md](docs/02-architecture.md).

## Quick start

MediaPipe needs **Python 3.12** (it does not install on 3.13 or 3.14 yet).

```bash
# 1. create a Python 3.12 virtual environment
python3.12 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate

# 2a. desktop coach (live webcam):
pip install -r requirements-local.txt
python app_local.py                  # press 'q' to quit

# 2b. or the web app (single photo):
pip install -r requirements.txt
uvicorn webapp.main:app --reload     # open http://127.0.0.1:8000
```

Step-by-step instructions are in
[docs/06-setup-and-run-sop.md](docs/06-setup-and-run-sop.md).

## Documentation

We wrote the notes so that a second-year student can explain every part in the
review.

| Doc | Topic |
|---|---|
| [00 - Project overview](docs/00-project-overview.md) | Short summary of the project. |
| [01 - Concepts explained](docs/01-concepts-explained.md) | AI, machine learning, computer vision, pose estimation, angles. |
| [02 - Architecture](docs/02-architecture.md) | How the two apps share one Python engine. |
| [03 - How it works](docs/03-pipeline-how-it-works.md) | Camera to OpenCV to MediaPipe to angles to feedback. |
| [04 - Dataset SOP](docs/04-dataset-sop.md) | How we collect and label our own photos. |
| [05 - Posture rules and math](docs/05-posture-rules-and-math.md) | The angles, formulas and thresholds. |
| [06 - Setup and run SOP](docs/06-setup-and-run-sop.md) | Install and run steps. |
| [07 - Deployment SOP](docs/07-deployment-vercel-sop.md) | How the web app is put online. |
| [08 - Team tasks](docs/08-team-tasks.md) | Who did what (five members). |
| [09 - Viva Q&A](docs/09-viva-qa.md) | Likely questions and answers. |
| [10 - Project diary](docs/10-project-diary.md) | Weekly progress log. |
| [11 - Evaluation and metrics](docs/11-evaluation-and-metrics.md) | Accuracy on our dataset. |

## Team

| # | Member | Owns | Explains |
|---|---|---|---|
| 1 | (add name) | Pose engine / computer vision | OpenCV, MediaPipe, landmarks |
| 2 | (add name) | Posture math and rules | angles, classification |
| 3 | (add name) | Dataset and evaluation | data collection, accuracy |
| 4 | (add name) | Web app and deployment | client-server, hosting |
| 5 | (add name) | Desktop app, docs and coordination | end-to-end pipeline |

Details are in [docs/08-team-tasks.md](docs/08-team-tasks.md).

## Tools used

Python, [MediaPipe](https://developers.google.com/mediapipe) (pose model),
[OpenCV](https://opencv.org/), [FastAPI](https://fastapi.tiangolo.com/), and a
small dataset of photos collected by our team.

## Deployment

The web app runs on **Railway** using Docker, at
https://ai-posture-coach-production.up.railway.app.

We first tried Vercel, but its Python serverless functions have a size limit of
about 500 MB, and MediaPipe with OpenCV together are around 1.5 GB. A Docker host
works better for a computer-vision app. The details are in
[docs/07-deployment-vercel-sop.md](docs/07-deployment-vercel-sop.md).

## License

[MIT](LICENSE). The MediaPipe pose model is by Google (Apache-2.0).
