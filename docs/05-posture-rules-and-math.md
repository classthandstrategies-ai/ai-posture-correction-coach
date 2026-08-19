# 05 · Posture Rules & the Math Behind Them

Everything here is **school-level trigonometry**. No calculus, no AI. Code lives in
[`geometry.py`](../posture_engine/geometry.py) and
[`analysis.py`](../posture_engine/analysis.py); numbers live in
[`config.py`](../posture_engine/config.py).

## Coordinate reminder
Images use pixel coordinates where **x** grows to the right and **y** grows
**downward** (top row is y = 0). So a point that looks *higher* has a *smaller* y.

## The three measurements

### 1. Neck angle (forward-head / "tech neck")
Line from the **shoulder up to the ear**. If your head pokes forward, this line
leans away from vertical.

- Perfectly upright (ear above shoulder) → **0°**.
- Head far forward → large angle.
- **Healthy limit:** `neck_max_deg = 40°`. Above 40° → issue `forward_head`.

### 2. Back / torso angle (slouch)
Line from the **hip up to the shoulder**. A straight back is nearly vertical.

- Upright back → small angle.
- Leaning/hunching forward → larger angle.
- **Healthy limit:** `torso_max_deg = 12°`. Above 12° → issue `slouch`.

### 3. Shoulder tilt (uneven shoulders)
Line between the **left and right shoulders**. Level shoulders are horizontal.

- Level → **0°**.
- One shoulder higher → larger tilt.
- **Healthy limit:** `shoulder_tilt_max_deg = 7°`. Above 7° → issue `uneven_shoulders`.

## The formulas (and why)

### Deviation from vertical — used for neck & back
Given a lower point and an upper point, how far does the line lean from straight up?

```
dx    = upper.x - lower.x
dy_up = lower.y - upper.y     # "height": positive when upper is higher
angle = |atan2(dx, dy_up)| in degrees
```
- If `upper` is directly above `lower`, `dx = 0` → angle **0°** (perfect).
- The `atan2` function turns the two gaps into an angle. We take the absolute
  value so leaning left or right both count as "leaning".

### Deviation from horizontal — used for shoulder tilt
```
dx = |right.x - left.x|
dy = |right.y - left.y|
angle = atan2(dy, dx) in degrees        # 0° = level, 90° = stacked vertically
```
We use the **absolute** gaps so the answer is 0–90 and does **not** depend on
which shoulder we call "left". (This matters: when you face the camera, MediaPipe's
"left" shoulder is on the **right** side of the image. Without the abs, a level
pair of shoulders would wrongly read as ~180°. We found and fixed exactly this bug
during testing — see the regression test `test_deviation_from_horizontal_order_independent`.)

### Angle at a joint — general helper
`angle_three_points(a, b, c)` returns the angle at corner `b` using the dot-product
formula `cos θ = (BA·BC)/(|BA||BC|)`. We keep it for future rules (e.g. elbow or
knee bends), and it's a clean thing to explain in a viva.

## Where the thresholds come from
The defaults (40° / 12° / 7°) are sensible starting values based on common posture
guidance. But we don't have to guess — we **calibrate** them from our own dataset:

1. Collect photos we label as **good** posture.
2. `scripts/calibrate_thresholds.py` measures each angle on those good photos and
   sets the limit to `mean + 2 × standard-deviation` (covers ~95% of good cases).
3. The result is written to `posture_engine/thresholds.json`, which the engine
   loads automatically (falling back to the defaults if the file is absent).

This is the honest link between **our dataset** and the **rules**: the data
*decides* the healthy ranges instead of us hard-coding a guess.

## Worked example (real test photo)
For the sample image we tested:
- neck = **27.6°** (< 40 ✓), back = **6.0°** (< 12 ✓), shoulder tilt = **2.2°**
  (< 7 ✓) → verdict **GOOD**. All three lines are drawn on the annotated image so
  the numbers are visible.

## Limitations to state up front
- Angles need the relevant points to be **visible**; if the ear is hidden, we skip
  the neck check rather than guess.
- A single 2-D photo can't see depth perfectly; a side-on view gives the best
  neck/back reading, a front view gives the best shoulder reading. The app picks
  whatever it can measure reliably.
