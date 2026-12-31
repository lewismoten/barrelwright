// audio_preview.js — shared WebAudio sine-tone helper.
//
// Used by both the 3D viewer's click-to-hear preview (app.js) and the
// tuner's explicit "play reference tone" control (tuner.js), so there's
// one audio-context/oscillator implementation, not two slightly different
// copies.

let audioCtx = null;

export function getAudioContext() {
  if (!audioCtx) {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  }
  return audioCtx;
}

export function playTone(freqHz, durationS = 0.5) {
  const ctx = getAudioContext();
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  osc.type = "sine";
  osc.frequency.value = freqHz;
  gain.gain.setValueAtTime(0.0001, ctx.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.25, ctx.currentTime + 0.02);
  gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + durationS);
  osc.connect(gain).connect(ctx.destination);
  osc.start();
  osc.stop(ctx.currentTime + durationS + 0.02);
  return osc;
}
