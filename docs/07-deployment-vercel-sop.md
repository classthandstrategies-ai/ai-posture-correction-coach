# 07 · Deployment SOP (putting the web app online)

Goal: a **public URL** anyone can open to try the posture check.

> ✅ **This project is deployed at:**
> <https://ai-posture-coach-production.up.railway.app> (Railway + Docker).
>
> **What actually happened:** we first tried Vercel (Path B). The build failed with
> `Total bundle size (1538 MB) exceeds the maximum function size (500 MB)` — MediaPipe
> + OpenCV are simply too big for serverless. We then used **Railway with the
> Dockerfile (Path A)** and it worked on the first try. Lesson for the viva:
> *serverless is great for small functions, but heavy computer-vision libraries
> need a container host.*

## Important reality check (read this first)
Our web app needs the **computer-vision libraries** MediaPipe + OpenCV. These are
large and need a system graphics library (`libGL`). That makes the choice of host
matter:

| Host | Fit for this app | Why |
|---|---|---|
| **Docker host (Railway / Render / Fly.io / Cloud Run)** | ✅ **Recommended** | We ship a `Dockerfile` that installs `libGL` and the exact deps. Reliable, no size cap. |
| **Vercel (Python serverless)** | ⚠️ Possible but constrained | Serverless functions have a **~250 MB** unzipped size cap and a **stateless, short** runtime. MediaPipe + OpenCV are close to that limit and cold starts are slow. Good for a landing page; can be tight for the CV function. |

We built the app as a **standard FastAPI app**, so it deploys the same way to any
of these. Pick one path below.

---

## Path A (recommended): Railway with Docker
Railway builds our `Dockerfile`, which already installs `libGL` and pins deps.

1. Create a free account at [railway.app](https://railway.app) and install the CLI
   (`npm i -g @railway/cli`) or use the website.
2. From the project root:
   ```bash
   railway init            # create a new project
   railway up              # build the Dockerfile and deploy
   ```
3. Railway detects the `Dockerfile`, builds it, and gives you a public URL.
4. Open the URL → the posture web app is live.

**How it serves:** the container runs
`uvicorn webapp.main:app --host 0.0.0.0 --port $PORT` (see the `Dockerfile`).

> Render / Fly.io / Google Cloud Run work the same way — point them at the repo,
> they build the `Dockerfile`.

---

## Path B: Vercel (the original target)
Vercel serves the app as a Python serverless function via `api/index.py` and
`vercel.json`.

1. Install the CLI: `npm i -g vercel`.
2. From the project root:
   ```bash
   vercel            # first run: links the project, creates a preview URL
   vercel --prod     # promote to the production URL
   ```
3. Vercel installs `requirements.txt` and routes all traffic to the FastAPI app.

**If the build fails** (usually size or `libGL`):
- Trim `requirements.txt` to the minimum, and make sure OpenCV is the **headless**
  build (`opencv-python-headless`) so it doesn't need a screen.
- If it still won't fit the 250 MB function limit, use **Path A** — this is the
  expected outcome for heavy CV libraries, and it's not a failure of the app.
- Keep Vercel for a **landing page** that links to the Railway-hosted app.

---

## After deploying (any host)
1. **Test the public URL** on a phone: take a photo, confirm a verdict comes back.
2. **Update the links** in `README.md` and `webapp/static/index.html` (the GitHub
   button) to the live URL.
3. **Note it in the [project diary](10-project-diary.md).**

## Security & privacy notes
- Photos are analysed **in memory** and are **not saved** by the server.
- The app has no login and stores no personal data.
- The bundled MediaPipe model is Google's, under Apache-2.0.
