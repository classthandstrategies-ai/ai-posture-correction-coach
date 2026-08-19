# 08 · Team Tasks (5-person split)

Five members, five clear areas. Everyone **owns real code/work** *and* **a concept
to defend** in the viva, so "what did *you* do?" has a crisp answer for each person.

> Fill in the real names in the table, in `README.md`, and on the assessment form.

| # | Member | Owns (files) | The concept they explain |
|---|---|---|---|
| 1 | *(name)* | `posture_engine/pose.py` | OpenCV, MediaPipe, frames, 33 landmarks, inference |
| 2 | *(name)* | `posture_engine/geometry.py`, `analysis.py`, `feedback.py`, `config.py` | angles, coordinate maths, rules, classification |
| 3 | *(name)* | `dataset/`, `scripts/extract_landmarks.py`, `calibrate_thresholds.py`, `evaluate.py` | data collection, calibration, accuracy & confusion matrix |
| 4 | *(name)* | `webapp/`, `api/`, `vercel.json`, `Dockerfile` | client–server, serverless, request→response flow, deployment |
| 5 | *(name)* | `app_local.py`, all of `docs/`, project diary, slides | the end-to-end pipeline & project management |

---

## Member 1 — Computer Vision / Pose Engine
**Built:** the camera + MediaPipe layer (`pose.py`): opening images, converting
colours (BGR↔RGB), running the pose model, turning the 33 landmarks into pixel
coordinates, and drawing the skeleton + verdict.
**Can explain:** what a pixel/frame is, what MediaPipe is and why we use it, what
"inference on a pre-trained model" means, why we don't train it ourselves.
**"What did I do?":** "I made the part that turns a camera picture into 33 labelled
body points and draws the skeleton."

## Member 2 — Posture Logic & Math
**Built:** the decision brain (`geometry.py` + `analysis.py` + `feedback.py` +
`config.py`): the angle formulas, the rules that turn angles into GOOD/NEEDS_FIX,
the advice messages, and the thresholds. Also **found and fixed the shoulder-tilt
bug** (the ~180° wrap) and wrote the regression test for it.
**Can explain:** the neck/back/shoulder angle formulas, why we use angles instead
of comparing images, how thresholds decide the verdict.
**"What did I do?":** "I wrote the maths that measures posture angles and the rules
that decide if it's healthy."

## Member 3 — Dataset & Evaluation
**Built:** the dataset SOP and the three scripts (`extract_landmarks.py`,
`calibrate_thresholds.py`, `evaluate.py`). Collected and labelled the team's
photos, calibrated thresholds from the "good" samples, and produced the accuracy +
confusion-matrix report.
**Can explain:** how we collected our own data, what calibration does, what
accuracy/precision/recall/confusion matrix mean, and the ethics/consent side.
**"What did I do?":** "I built our dataset and measured how accurate the coach is."

## Member 4 — Web App & Deployment
**Built:** the FastAPI server (`webapp/main.py`), the browser UI
(`webapp/static/`), the Vercel entry (`api/index.py`, `vercel.json`) and the
`Dockerfile`, and deployed the public site.
**Can explain:** how a browser talks to a Python server, what "serverless" means
and why it can't hold a live webcam, how one photo becomes a JSON verdict.
**"What did I do?":** "I built the website and put it online so anyone can try it."

## Member 5 — Live App + Documentation / PM
**Built:** the real-time desktop coach (`app_local.py`) including the webcam loop,
snapshot capture and session logging; and **all** the documentation, the project
diary and the presentation. Coordinated who does what and kept the timeline.
**Can explain:** the whole pipeline end-to-end and how the pieces fit; can answer
"give me the big picture" questions.
**"What did I do?":** "I built the live webcam demo and wrote up how the whole
system works, and kept the team on track."

---

## Shared responsibilities (everyone)
- Read [01 · Concepts](01-concepts-explained.md) so **anyone** can answer basic
  questions if a teammate is stuck.
- Rehearse the [viva Q&A](09-viva-qa.md).
- Test the app on your own laptop before the review.

## Suggested integration points
- Members 1 & 2 agree on the **landmark dict format** (`{name: (x, y, visibility)}`)
  — that's the contract between detection and analysis.
- Member 3 feeds calibrated numbers into Member 2's `config.py`/`thresholds.json`.
- Member 4 imports Members 1+2's engine unchanged; Member 5's local app does too.
