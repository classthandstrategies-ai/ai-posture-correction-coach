# 03 · How It Works — the pipeline, step by step

This follows a single frame/photo through the code. File and function names are
real, so you can open them while reading.

```
 Webcam / photo
      │
      ▼
 [1] OpenCV reads the image  ......................  cv2.VideoCapture / cv2.imread
      │        (a NumPy grid of BGR pixels)
      ▼
 [2] Convert BGR → RGB  ...........................  pose.py: cv2.cvtColor
      │
      ▼
 [3] MediaPipe finds 33 landmarks (inference)  ....  pose.py: self._pose.process()
      │        (x, y as fractions 0..1 + visibility)
      ▼
 [4] Scale fractions → pixels, keep 9 named points   pose.py: detect() returns a dict
      │
      ▼
 [5] Pick the best-seen body side (left/right)  ...  analysis.py: _pick_side()
      │
      ▼
 [6] Measure angles (neck, back, shoulder tilt)  ..  analysis.py + geometry.py
      │
      ▼
 [7] Compare to healthy thresholds → issues  ......  analysis.py: analyze()
      │
      ▼
 [8] Build GOOD / NEEDS_FIX + advice messages  ....  analysis.py + feedback.py
      │
      ▼
 [9] Draw skeleton + banner + measured lines  .....  pose.py: draw()
      │
      ▼
 Show it (window)  or  send JSON (web)
```

## Step-by-step in words

**[1] Read the image.** OpenCV gives us the picture as a grid of numbers. Colours
are stored in **BGR** order (Blue, Green, Red) — an OpenCV quirk.

**[2] Fix the colours.** MediaPipe expects **RGB**, so we swap the channels. (Skip
this and the model sees "blue skin" and works poorly.)

**[3] Find the body.** MediaPipe's pose model runs and returns up to 33 landmarks.
This is the only "AI" step — it's **inference** on a **pre-trained** model.

**[4] Turn fractions into pixels.** MediaPipe returns each point as a fraction of
the image (e.g. `x = 0.42`). We multiply by the image width/height to get real
pixel positions, because our angle maths needs real distances. We keep the 9
points we care about (ears, shoulders, hips, knees, nose).

**[5] Choose a side.** For a side-on photo only one side of the body is visible.
We pick whichever side (left/right) the camera sees most clearly, using the
visibility scores.

**[6] Measure angles** (see [doc 05](05-posture-rules-and-math.md) for formulas):
- **neck** = lean of the *shoulder → ear* line from vertical,
- **back** = lean of the *hip → shoulder* line from vertical,
- **shoulder tilt** = tilt of the *shoulder ↔ shoulder* line from level.

**[7] Apply the rules.** Each angle is compared to a threshold from
`config.py`. Too big → add an *issue code* (`forward_head`, `slouch`,
`uneven_shoulders`).

**[8] Decide + phrase.** No issues → **GOOD** (green). Any issue → **NEEDS_FIX**
(red) plus a friendly message per issue from `feedback.py`.

**[9] Draw.** We draw the full skeleton, a coloured banner (green/red/yellow), the
exact **lines we measured** (so a reviewer can literally see the neck/back/shoulder
lines), and the angle numbers.

## The two apps just wrap this pipeline
- **`app_local.py`** runs steps [1]–[9] in a loop, ~20–30 times a second, showing
  a live window. Press `q` to quit, `s` to save a snapshot for the dataset.
- **`webapp/main.py`** runs steps [1]–[9] **once** per uploaded photo and returns
  the result as JSON.

Because both call the same `posture_engine`, steps [3]–[8] are **identical** in
both — write once, use twice.
