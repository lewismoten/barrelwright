// tuner.js — browser-based electronic tuner for the tuning jig
// (jigs/tuning-jig.md) and the pitch-verification procedure
// (docs/design/04-tuning-and-verification.md): "compare against a
// reference pitch... trim in small increments... retest," using the
// browser itself as the "cheap electronic tuner" those docs already
// recommend, instead of requiring a separate phone app.
//
// Two independent pieces, both gated behind explicit user action (no mic
// permission prompt on page load):
//   1. Reference tone playback (reuses audio_preview.js's playTone).
//   2. Live mic pitch detection: getUserMedia -> AnalyserNode -> a
//      dependency-free autocorrelation (ACF) pitch detector, run on a
//      throttled loop and compared in cents against the current target
//      pipe's frequency_hz (target_pipe.js).
//
// The autocorrelation technique here (trim near-silence, find the first
// correlation dip then the peak after it, parabolic-interpolate the peak)
// is the standard, widely-documented approach used in browser guitar-tuner
// demos (e.g. the long-circulated "autoCorrelate" pattern) — general DSP
// knowledge, not tied to any proprietary plan set, same attribution stance
// as the rest of this repo (docs/research/sources.md).

import { playTone } from "./audio_preview.js";
import { frequencyForMidi, midiToName } from "./pipe_scale.js";
import { onTargetChange, getCurrentTarget } from "./target_pipe.js";

const startBtn = document.getElementById("tuner-start");
const playRefBtn = document.getElementById("tuner-play-ref");
const targetEl = document.getElementById("tuner-target");
const freqEl = document.getElementById("tuner-freq");
const noteEl = document.getElementById("tuner-note");
const centsEl = document.getElementById("tuner-cents");
const statusEl = document.getElementById("tuner-status");
const needleEl = document.getElementById("tuner-needle");

const FFT_SIZE = 2048;
const UPDATE_EVERY_N_FRAMES = 3; // throttle: O(n^2) ACF is not free, ~20fps is plenty for a tuner
const MIN_RMS = 0.01; // below this, treat the buffer as silence/noise floor

let audioCtx = null;
let analyser = null;
let micStream = null;
let timeBuf = null;
let rafId = null;
let frameCount = 0;
let running = false;

onTargetChange((target) => {
  targetEl.textContent = target
    ? `${target.note_name} (MIDI ${target.midi_note}, ${target.frequency_hz} Hz) — from ${target.source}`
    : "none selected yet — click a pipe in the 3D view or pick a note in the generator panel above";
});

playRefBtn.addEventListener("click", () => {
  const target = getCurrentTarget();
  if (!target) {
    statusEl.textContent = "No target pipe selected yet — pick one above first.";
    return;
  }
  playTone(target.frequency_hz, 1.0);
});

startBtn.addEventListener("click", async () => {
  if (running) {
    stopTuner();
    return;
  }
  try {
    micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch (err) {
    statusEl.textContent = `Microphone access denied or unavailable: ${err.message}`;
    console.error(err);
    return;
  }

  audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  const source = audioCtx.createMediaStreamSource(micStream);
  analyser = audioCtx.createAnalyser();
  analyser.fftSize = FFT_SIZE;
  timeBuf = new Float32Array(analyser.fftSize);
  source.connect(analyser);

  running = true;
  startBtn.textContent = "Stop tuner / release microphone";
  statusEl.textContent = "Listening…";
  frameCount = 0;
  loop();
});

function stopTuner() {
  running = false;
  if (rafId) cancelAnimationFrame(rafId);
  if (micStream) {
    for (const track of micStream.getTracks()) track.stop();
    micStream = null;
  }
  if (audioCtx) {
    audioCtx.close();
    audioCtx = null;
  }
  startBtn.textContent = "Start tuner / enable microphone";
  statusEl.textContent = "Stopped.";
  freqEl.textContent = "—";
  noteEl.textContent = "—";
  centsEl.textContent = "—";
  needleEl.style.transform = "translateX(0)";
}

function loop() {
  if (!running) return;
  rafId = requestAnimationFrame(loop);
  frameCount++;
  if (frameCount % UPDATE_EVERY_N_FRAMES !== 0) return;

  analyser.getFloatTimeDomainData(timeBuf);
  const freq = autoCorrelate(timeBuf, audioCtx.sampleRate);

  if (freq === -1) {
    statusEl.textContent = "Listening… (too quiet / no clear pitch)";
    freqEl.textContent = "—";
    noteEl.textContent = "—";
    centsEl.textContent = "—";
    needleEl.style.transform = "translateX(0)";
    return;
  }

  const nearest = nearestNote(freq);
  freqEl.textContent = `${freq.toFixed(1)} Hz`;
  noteEl.textContent = `${nearest.name} (nearest equal-temperament note)`;

  const target = getCurrentTarget();
  if (target) {
    const cents = centsBetween(freq, target.frequency_hz);
    const sign = cents > 0 ? "+" : "";
    centsEl.textContent = `${sign}${cents.toFixed(1)} cents ${cents >= 0 ? "sharp" : "flat"} of ${target.note_name}`;
    statusEl.textContent = "Listening…";
    // Needle: clamp to +/-50 cents for the visual swing.
    const clamped = Math.max(-50, Math.min(50, cents));
    needleEl.style.transform = `translateX(${clamped}px)`;
  } else {
    centsEl.textContent = "(no target pipe selected — pick one above to see cents off)";
  }
}

function centsBetween(freqHz, targetFreqHz) {
  return 1200 * Math.log2(freqHz / targetFreqHz);
}

function nearestNote(freqHz) {
  const midi = Math.round(69 + 12 * Math.log2(freqHz / 440));
  return { midi, name: midiToName(midi), freq: frequencyForMidi(midi) };
}

/**
 * Autocorrelation-based fundamental frequency estimate for one time-domain
 * buffer. Returns -1 if the signal is too quiet / has no clear periodicity.
 */
function autoCorrelate(buf, sampleRate) {
  const SIZE = buf.length;

  let rms = 0;
  for (let i = 0; i < SIZE; i++) rms += buf[i] * buf[i];
  rms = Math.sqrt(rms / SIZE);
  if (rms < MIN_RMS) return -1;

  // Trim near-silent lead-in/trail-off so the correlation isn't diluted by
  // flat regions at the buffer edges.
  let start = 0;
  let end = SIZE - 1;
  const thresh = 0.2;
  for (let i = 0; i < SIZE; i++) {
    if (Math.abs(buf[i]) > thresh) {
      start = i;
      break;
    }
  }
  for (let i = SIZE - 1; i > 0; i--) {
    if (Math.abs(buf[i]) > thresh) {
      end = i;
      break;
    }
  }
  const trimmed = buf.subarray(start, end > start ? end : SIZE - 1);
  const n = trimmed.length;
  if (n < 8) return -1;

  const c = new Float64Array(n);
  for (let lag = 0; lag < n; lag++) {
    let sum = 0;
    for (let i = 0; i < n - lag; i++) sum += trimmed[i] * trimmed[i + lag];
    c[lag] = sum;
  }

  // Find the first downward-then-upward turn (skip the trivial lag-0 peak),
  // then take the largest peak after that turn as the period estimate.
  let d = 0;
  while (d < n - 1 && c[d] > c[d + 1]) d++;

  let maxVal = -Infinity;
  let maxPos = -1;
  for (let i = d; i < n; i++) {
    if (c[i] > maxVal) {
      maxVal = c[i];
      maxPos = i;
    }
  }
  if (maxPos <= 0) return -1;

  // Parabolic interpolation around the peak for sub-sample precision.
  let T0 = maxPos;
  if (T0 > 0 && T0 < n - 1) {
    const x1 = c[T0 - 1];
    const x2 = c[T0];
    const x3 = c[T0 + 1];
    const a = (x1 + x3 - 2 * x2) / 2;
    const b = (x3 - x1) / 2;
    if (a !== 0) T0 = T0 - b / (2 * a);
  }
  if (T0 <= 0) return -1;

  return sampleRate / T0;
}
