# 01 - Concepts Explained (from absolute zero)

This is the "learn the project from the ground up" document. If your supervisor
asks the definition and working of **every single term**, read this. Each idea is
built on the one before it.

---

## 1. Artificial Intelligence (AI)
**Definition:** AI is a branch of computer science that lets computers do tasks
that normally need human intelligence (recognising faces, understanding speech,
making decisions).

AI learns **patterns** from data and uses them to make decisions.

- **Narrow AI** - good at *one* task (face unlock, chess, Google Translate).
 **Our project uses Narrow AI.**
- **General AI** - can do *any* intellectual task a human can. **Does not exist yet.**

## 2. Machine Learning (ML)
**Definition:** ML is a *part of* AI. Instead of writing every rule by hand, we
show the computer many **examples** and it learns the patterns itself.

> AI = making machines intelligent. ML = one *way* to do it, using data.

## 3. Deep Learning (DL)
**Definition:** DL is a *part of* ML that uses **neural networks** with many
layers. It is excellent for images, video, speech and language.

Why we need it: writing hand rules to find a shoulder in a photo is nearly
impossible. Deep learning **learns** what a shoulder looks like from examples.

> Relationship: **AI contains ML contains Deep Learning.** (contains means "contains".)

## 4. Computer Vision (CV)
**Definition:** CV is the branch of AI that lets computers **understand images
and video**.
- A human looks at a photo and sees a person.
- A computer sees a grid of numbers (pixels) and must *figure out* there's a person.

**Our project is a Computer Vision project.**

---

## 5. The building blocks of an image

### Pixel
The smallest dot in an image. Each colour pixel stores three numbers: **R**ed,
**G**reen, **B**lue (each 0-255).

### Image
A **grid (matrix) of pixels**. A 1000×667 photo is a grid 1000 wide and 667 tall.
> In code, the grid is stored rows-first: position `(x, y)` where **x** goes
> right and **y** goes **down** (row 0 is the top). We handle this carefully in
> [`geometry.py`](../posture_engine/geometry.py).

### Frame
One single image taken from a video.

### Video
Many frames shown quickly (often 30 per second). We analyse **each frame on its
own**.

### Webcam
The input device that gives us live frames to analyse.

---

## 6. Pose Estimation (the heart of the project)
**Definition:** Pose estimation means finding the **positions of a person's body
joints** in an image (nose, shoulders, elbows, hips, knees…).

Instead of understanding the whole person, the AI just finds these key points.

### Keypoint / Landmark
One detected body point (e.g. "left shoulder"). MediaPipe finds **33** of them.

### Coordinates
Every landmark has an **(x, y)** position:
- **x** = how far from the left (in pixels)
- **y** = how far from the top (in pixels)

Example: `left_shoulder = (420, 180)` -> 420 px from the left, 180 px from the top.
Each landmark also has a **visibility** score (0-1): how sure the model is that it
can see that point.

### Skeleton
After finding the landmarks, we join them with lines to make a **virtual
skeleton**. It's not an X-ray - just dots connected by lines. It makes posture
easy to analyse because we look at a handful of joints instead of a million pixels.

---

## 7. The tools we use

### MediaPipe
A free library from **Google** for pose estimation. It detects **33 body
landmarks** in real time and is fast enough for a laptop. We use its classic
"Pose Solution". See [`pose.py`](../posture_engine/pose.py).

### OpenCV
**Open**-Source **C**omputer **V**ision library. It handles the *image* work:
open the webcam, read frames, change colours, draw the skeleton, save pictures.

> **They work together:** OpenCV gets and shows the pictures; MediaPipe finds the
> body points inside them.

---

## 8. Model, Training, Inference, Pre-trained

### Model
The trained AI program. You give it an image; it predicts the landmarks.

### Training
Teaching a model using **huge** amounts of labelled examples. This needs powerful
GPUs and lots of time. **We do NOT train the pose model.**

### Pre-trained model
A model **already trained by experts** (here, Google), ready to use - like using
ChatGPT instead of building it.

### Inference
**Using** a trained model to make predictions. **Our project only does
inference** with MediaPipe.

> Training = learning. Inference = using what was learned.

---

## 9. From landmarks to a posture verdict (our own logic)
MediaPipe gives us the *dots*. **We** wrote the part that decides good vs bad,
using school-level geometry - no AI needed here:

1. Pick a few important points: **ear, shoulder, hip** (and both shoulders).
2. Measure **angles**:
 - **Neck angle** - how far the line *shoulder -> ear* leans from straight up.
 Big lean = **forward head** ("tech neck").
 - **Back/torso angle** - how far the line *hip -> shoulder* leans from straight
 up. Big lean = **slouching**.
 - **Shoulder tilt** - how far the line between the two shoulders tilts from
 level. Big tilt = **uneven shoulders**.
3. Compare each angle to a **healthy range** (a threshold number).
4. Outside the range -> flag the problem and show advice.

The exact formulas and threshold numbers are in
[05 - Posture rules & math](05-posture-rules-and-math.md).

### Why angles instead of comparing whole images?
Angles are **robust**: they stay the same whether you're near or far from the
camera, tall or short, wearing a jacket or a t-shirt. Comparing raw images would
break with every change in size, distance or clothing.

---

## 10. Is this "really AI"?
Yes. The **pose-estimation** stage is a pre-trained **deep-learning** model doing
inference. On top of that we add a transparent **rule-based** decision layer
(the geometry). This "AI perception + explainable rules" design is common in real
products because it is accurate *and* easy to explain - which is perfect for a
viva. See the honest discussion in [09 - Viva Q&A](09-viva-qa.md).
