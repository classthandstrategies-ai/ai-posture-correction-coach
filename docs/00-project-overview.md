# 00 - Project Overview

## Summary
The AI Posture Correction Coach watches a person through a camera and tells them
when their sitting posture is not good and how to fix it.

## Why we chose this problem
Students and office workers spend many hours bent over laptops and phones. Bad
posture such as a forward head ("tech neck"), a slouched back, or uneven
shoulders can cause neck and back pain over time. Most people do not notice they
are slouching until it starts to hurt. A normal webcam and some software can
remind them to sit up straight.

## What we built
Two programs that share one Python module (`posture_engine/`):

1. Desktop app (`app_local.py`) - opens the webcam and shows live green/red
 feedback. This is what we demonstrate at the exhibition.
2. Web app (`webapp/`) - a website where anyone can take a photo and get a
 posture check. It is put online so reviewers can try it on their own phones.

## How it works, in short
The camera image goes to the MediaPipe model, which finds 33 body points. We
measure a few angles (neck, back, shoulders) using trigonometry. If an angle is
outside the normal range, the app shows a warning with advice; otherwise it shows
that the posture is fine.

## What makes it a proper project
- It uses computer vision and a pre-trained deep-learning pose model.
- We collect and label our own dataset of posture photos, use it to set the
 normal ranges, and use it to measure how accurate the app is.
- We report accuracy and a confusion matrix (see doc 11).
- It is deployed as a live website, not only run on our laptop.

## Scope
- It checks the posture of one person facing the camera.
- It runs on a normal laptop CPU, without a GPU.
- It is not a medical device and does not give any medical diagnosis.
- It does not identify who the person is; it only looks at body angles.

## Where to read next
If any term (AI, model, landmark, angle) is new, start with
[01 - Concepts explained](01-concepts-explained.md). Then
[03 - How it works](03-pipeline-how-it-works.md) goes through the code step by
step.
