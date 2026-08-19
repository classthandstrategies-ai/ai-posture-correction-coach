# 10 · Project Diary

A running log of what we did each week. Fill in real dates and names; add rows as
you go. (Mirror this into the official `ProjectDiary` form for submission.)

**Project:** AI Posture Correction Coach · **Course:** DSN2098 Project Exhibition-I
**Team:** *(member 1–5 names)* · **Guide:** *(name)*

| Week | Dates | Planned | Done | Who | Remarks / blockers |
|---|---|---|---|---|---|
| 1 | | Pick topic, study the problem | Chose "AI Posture Correction Coach"; read up on posture health & computer vision | All | Topic approved |
| 2 | | Learn the concepts | Studied AI/ML/DL/CV, pose estimation, MediaPipe, OpenCV (see doc 01) | All | — |
| 3 | | Set up tools & repo | Python 3.12 env; created GitHub repo; project skeleton | M1, M4, M5 | MediaPipe needs Python 3.12 (not 3.13/3.14) |
| 4 | | Build the pose engine | `pose.py` (MediaPipe detection + skeleton drawing) | M1 | 33 landmarks working on test images |
| 5 | | Build the posture logic | `geometry.py`, `analysis.py`, `config.py`, `feedback.py`; unit tests | M2 | Angle rules for neck/back/shoulders |
| 6 | | Live desktop app | `app_local.py` real-time webcam coach with green/red feedback | M5, M1 | Runs at ~real time on laptop CPU |
| 7 | | Web app + UI | FastAPI server + browser page; `/api/analyze` | M4 | One-photo analysis; clean UI |
| 8 | | Dataset collection | Captured & labelled our own posture photos (doc 04) | M3 | Balanced classes across teammates |
| 9 | | Calibration & evaluation | Calibrated thresholds; ran accuracy + confusion matrix (doc 11) | M3, M2 | Tuned thresholds from our data |
| 10 | | Testing & bug-fixing | Found & fixed shoulder-tilt 180° bug; added regression test; full pytest green | M2, All | Real-photo testing paid off |
| 11 | | Deployment | Deployed to a public URL. Vercel rejected the 1.5 GB CV bundle (500 MB limit), so deployed on Railway via Docker: https://ai-posture-coach-production.up.railway.app | M4 | Live! Serverless too small for CV libs |
| 12 | | Docs & rehearsal | Finished docs; rehearsed viva Q&A; built slides | M5, All | Ready for review |

## Milestones checklist
- [ ] Concepts understood by all members
- [ ] Live desktop demo runs on the exhibition laptop
- [ ] Web app live at a public URL
- [ ] Own dataset collected & labelled
- [ ] Thresholds calibrated from our data
- [ ] Accuracy / confusion matrix reported
- [ ] All unit tests passing
- [ ] Viva Q&A rehearsed
- [ ] Slides ready

## Notes / decisions log
- **Chose MediaPipe (pre-trained)** over training our own model — justified in doc 09.
- **Two apps, one engine** — live desktop + web, sharing `posture_engine` (doc 02).
- **Switched to MediaPipe 0.10.x Solutions API** for reliable CPU-only pose on
  Windows/Mac/Linux (newer 1.x builds crashed on macOS trying to use the GPU).
- **Deployment:** Docker-based host (Railway) is the reliable path for the CV
  libraries; Vercel kept as an option/landing page (doc 07).
