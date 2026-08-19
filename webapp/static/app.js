/*
 * app.js — the ONLY JavaScript in the project.
 *
 * It does the two things a website must do that Python-in-the-browser cannot:
 *   1. open the webcam and grab a photo, and
 *   2. send that photo to our Python server and show the answer.
 *
 * There is NO posture logic here. All measuring and judging happens in Python
 * (posture_engine). This file is deliberately small and commented so a
 * 3rd-semester student can explain every step.
 */

const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const camMsg = document.getElementById("camMsg");
const startBtn = document.getElementById("startBtn");
const shotBtn = document.getElementById("shotBtn");
const fileInput = document.getElementById("fileInput");

const spinner = document.getElementById("spinner");
const placeholder = document.getElementById("placeholder");
const resultImgWrap = document.getElementById("resultImgWrap");
const resultImg = document.getElementById("resultImg");
const verdict = document.getElementById("verdict");
const statusPill = document.getElementById("statusPill");
const anglesBox = document.getElementById("angles");
const adviceList = document.getElementById("advice");

let stream = null;

// --- 1. Start the webcam -------------------------------------------------------
startBtn.addEventListener("click", async () => {
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" }, audio: false });
    video.srcObject = stream;
    camMsg.hidden = true;
    shotBtn.disabled = false;
    startBtn.textContent = "Camera on";
    startBtn.disabled = true;
  } catch (err) {
    camMsg.textContent = "Could not open the camera. You can still upload a photo below.";
  }
});

// --- 2a. Take a photo from the webcam -----------------------------------------
shotBtn.addEventListener("click", () => {
  if (!video.videoWidth) return;
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(video, 0, 0);
  const dataUrl = canvas.toDataURL("image/jpeg", 0.9);
  sendJson(dataUrl);
});

// --- 2b. Or analyze a chosen photo file ---------------------------------------
fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];
  if (!file) return;
  const form = new FormData();
  form.append("image", file);
  sendForm(form);
});

// --- 3. Talk to the Python server ---------------------------------------------
async function sendJson(dataUrl) {
  await callServer("/api/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ image_base64: dataUrl }),
  });
}

async function sendForm(form) {
  await callServer("/api/analyze-file", { method: "POST", body: form });
}

async function callServer(url, options) {
  showLoading();
  try {
    const res = await fetch(url, options);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Something went wrong.");
    render(data);
  } catch (err) {
    showError(err.message);
  }
}

// --- 4. Show the answer --------------------------------------------------------
function showLoading() {
  placeholder.hidden = true;
  resultImgWrap.hidden = true;
  verdict.hidden = true;
  adviceList.innerHTML = "";
  spinner.hidden = false;
}

function showError(msg) {
  spinner.hidden = true;
  placeholder.hidden = false;
  placeholder.textContent = msg;
}

function render(data) {
  spinner.hidden = true;

  // annotated image
  if (data.annotated_image) {
    resultImg.src = data.annotated_image;
    resultImgWrap.hidden = false;
    placeholder.hidden = true;
  }

  // status pill
  verdict.hidden = false;
  const map = {
    GOOD: ["good", "Great posture 🎉"],
    NEEDS_FIX: ["bad", "Needs a fix"],
    NO_PERSON: ["warn", "No person detected"],
  };
  const [cls, label] = map[data.status] || ["warn", data.status];
  statusPill.className = "pill " + cls;
  statusPill.textContent = label;

  // angle chips
  anglesBox.innerHTML = "";
  const nice = { neck_deg: "Neck", torso_deg: "Back", shoulder_tilt_deg: "Shoulders" };
  Object.entries(data.angles || {}).forEach(([k, v]) => {
    const chip = document.createElement("span");
    chip.className = "chip";
    chip.innerHTML = `${nice[k] || k}: <b>${v}°</b>`;
    anglesBox.appendChild(chip);
  });

  // advice
  adviceList.innerHTML = "";
  (data.messages || []).forEach((m) => {
    const li = document.createElement("li");
    li.innerHTML = `<b>${m.tag}</b>${m.advice}`;
    adviceList.appendChild(li);
  });
}
