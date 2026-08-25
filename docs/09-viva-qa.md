# 09 - Viva / Reviewer Q&A

Rehearse these. Answers are short and honest - say what's true, don't over-claim.

## Concept questions

**Q: What is your project in one sentence?**
A camera-based coach that finds body joints with a pre-trained AI pose model,
measures neck/back/shoulder angles with trigonometry, and tells the user in real
time how to fix their posture.

**Q: Is this really AI, or just if-else?**
Both, on purpose. The **perception** step (finding 33 body points) is a
pre-trained **deep-learning** model doing inference - that's the AI. On top we add
an **explainable rule layer** (angles vs thresholds). This "AI + transparent rules"
design is common in real products because it's accurate *and* easy to justify.

**Q: Why MediaPipe instead of training your own model?**
Training a pose model needs huge labelled datasets, powerful GPUs and weeks of
compute. MediaPipe is already trained by Google, accurate, fast, free, and runs on
a laptop CPU in real time. Rebuilding it would add no value to the project.

**Q: Then where is *your* work / your data?**
Two places: (1) the **posture logic** - the angle maths and rules are ours; (2) our
**own dataset** - we collected and labelled posture photos, used them to
*calibrate* the healthy thresholds, and *measured* the app's accuracy (doc 11).

**Q: Why measure angles instead of comparing images?**
Angles are **robust** to body size, distance from the camera and clothing.
Comparing raw images would break whenever any of those change.

**Q: Why not use only OpenCV?**
OpenCV can open the camera and draw, but it doesn't understand body joints.
MediaPipe provides the AI that locates the joints; OpenCV handles the pictures.
They work together.

**Q: What are the 33 landmarks?**
Named body points from Google's BlazePose layout - nose, eyes, ears, shoulders,
elbows, wrists, hips, knees, ankles, etc. We use 9 of them (ears, shoulders, hips,
knees, nose) for posture.

**Q: What is inference vs training?**
Training = the model *learns* from millions of examples (done by Google).
Inference = *using* the trained model to predict on a new image (what we do).

## Technical / code questions

**Q: Walk me through what happens to one frame.**
See [doc 03](03-pipeline-how-it-works.md): read image -> BGR->RGB -> MediaPipe finds
landmarks -> scale to pixels -> pick the visible side -> measure 3 angles -> compare to
thresholds -> GOOD/NEEDS_FIX + advice -> draw skeleton & banner.

**Q: How exactly do you compute the neck angle?**
Take the shoulder and the ear. Measure how far the shoulder->ear line leans from
vertical using `atan2(dx, height)`. Above 40° we flag "forward head". Formula and
code in [doc 05](05-posture-rules-and-math.md).

**Q: Where do the threshold numbers come from?**
Sensible defaults (40°/12°/7°), which we can **calibrate** from our own "good"
photos using `mean + 2-std` (`scripts/calibrate_thresholds.py`). Data-driven, not
guessed.

**Q: Did you hit any bugs? How did you find them?**
Yes - testing on a real photo, the shoulder tilt read **177.8°** instead of ~2°.
When you face the camera, MediaPipe's "left" shoulder is on the image's right, so
our left/right subtraction wrapped the angle near 180°. We fixed it by using
absolute gaps and added a regression test. (Good story: it shows we *tested* and
*debugged*, not just wrote code.)

**Q: How is it 100% Python if there's a website?**
All the logic - detection, angle maths, decisions - is Python in `posture_engine`.
The web page has a little unavoidable HTML/JS to open the camera and show the
result; it does **no** posture logic. See [doc 02](02-architecture.md).

**Q: Why two separate apps?**
A website's server (especially serverless) is short-lived and has no camera, so it
can't stream live video - it analyses one photo. Live real-time video runs locally
where the camera is. Both share one engine.

**Q: How do you know it's accurate?**
We run `scripts/evaluate.py` on our labelled dataset and report accuracy,
precision, recall and a confusion matrix ([doc 11](11-evaluation-and-metrics.md)).

**Q: How did you test the code?**
`pytest` unit tests: the geometry maths against hand-worked answers, the rules
against synthetic body points (good/forward-head/slouch/uneven), and the web API
end-to-end. Plus manual testing on real photos and the live webcam.

## "Gotcha" / limitations questions

**Q: What are the limitations?**
It needs the relevant joints to be visible; a single 2-D photo has limited depth;
side view is best for neck/back, front view for shoulders; it assumes one person.
It is **not** a medical device.

**Q: What would you improve with more time?**
Add more posture types (e.g. crossed legs, screen-too-low), smooth the live verdict
over several frames to reduce flicker, grow the dataset across more people, and add
optional voice/sound alerts.

**Q: Does it store or send my photos anywhere?**
No. The server analyses the photo in memory and does not save it. There's no login
and no personal data collected.

**Q: Could it work on a phone?**
The web app already works from a phone browser (it uses the phone camera to take a
photo). Continuous real-time on-device would be future work.
