# 00 · Project Overview

## The one-line pitch
An **AI Posture Correction Coach** watches you through a camera and tells you, in
real time, when your sitting posture is unhealthy and how to fix it.

## The problem we're solving
Students and desk workers spend hours hunched over laptops and phones. Bad
posture — a forward head ("tech neck"), a slouched back, or uneven shoulders —
causes neck pain, back pain and long-term spine problems. Most people don't
notice they're slouching until it hurts. A cheap webcam + some clever software
can give a gentle nudge to sit up straight.

## What we built
Two programs that share **one** Python "brain" (`posture_engine/`):

1. **Live desktop coach** (`app_local.py`) — opens the webcam and gives instant
   green/red feedback. This is the demo we run at the exhibition booth.
2. **Web app** (`webapp/`) — a public website where anyone can take a photo and
   get a posture check. This is deployed online so reviewers can try it from
   their own phones.

## How it works in one breath
Camera → find 33 body points with Google's **MediaPipe** model → measure a few
**angles** (neck, back, shoulders) with simple trigonometry → if an angle is
outside the healthy range, show a **red warning** with advice; otherwise **green**.

## What makes it a real project (not just a toy)
- **Computer Vision + AI:** it uses a pre-trained deep-learning pose model.
- **Our own dataset:** we collect and label our own posture photos, use them to
  *calibrate* the healthy ranges, and *measure* how accurate the app is.
- **Real evaluation:** we report accuracy and a confusion matrix (see doc 11).
- **Deployed:** it runs as a live website, not only on our laptop.

## Honest scope (what it is / isn't)
- ✅ It detects **sitting/standing posture** for **one person** facing the camera.
- ✅ It runs on a normal laptop CPU — no expensive GPU needed.
- ❌ It is **not** a medical device and gives **no** medical diagnosis.
- ❌ It does not recognise *who* you are; it only looks at body angles.

## Where to read more
Start with [01 · Concepts explained](01-concepts-explained.md) if any term
(AI, model, landmark, angle…) is unfamiliar. Then [03 · Pipeline](03-pipeline-how-it-works.md)
walks through the code path step by step.
