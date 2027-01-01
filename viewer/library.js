// library.js — loads accompaniments/catalog.json and tools/program_reader
// tune files, renders a list with an honest real-vs-not-yet-transcribed
// split, and plays real transcriptions back with simple WebAudio sine
// tones (melodic preview only -- see viewer/LIBRARY.md for why this is
// not a barrel organ simulation).

import { playTone } from "./audio_preview.js";

const listEl = document.getElementById("catalog-list");
const statusEl = document.getElementById("library-status");

function noteNameFromMidi(midi) {
  const names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
  const octave = Math.floor(midi / 12) - 1;
  return `${names[midi % 12]}${octave}`;
}

function midiToFreq(midi) {
  return 440 * Math.pow(2, (midi - 69) / 12);
}

// Plays a note sequence (from a tools/program_reader/tunes/*.json file:
// {tempo_bpm, notes:[{midi,beats}]}) as a simple monophonic preview.
// Returns a stop() function so a second click can cancel an in-progress
// playback instead of stacking notes.
function playSequence(tuneData, onDone) {
  const beatSeconds = 60 / (tuneData.tempo_bpm || 100);
  let t = 0;
  const timers = [];
  for (const n of tuneData.notes) {
    const durS = n.beats * beatSeconds;
    const freq = midiToFreq(n.midi);
    const timer = setTimeout(() => playTone(freq, durS * 0.92), t * 1000);
    timers.push(timer);
    t += durS;
  }
  const doneTimer = setTimeout(onDone, t * 1000 + 50);
  timers.push(doneTimer);
  return () => {
    for (const timer of timers) clearTimeout(timer);
    onDone();
  };
}

let activeStop = null;

function renderEntry(entry, tuneDataByFile) {
  const li = document.createElement("li");
  li.className = "catalog-entry";

  const title = document.createElement("div");
  title.className = "catalog-title";
  title.textContent = entry.title;
  li.appendChild(title);

  const meta = document.createElement("div");
  meta.className = "catalog-meta";
  const composer = entry.composer || "Unknown/anonymous";
  const arranger = entry.arranger ? ` (arr. ${entry.arranger})` : "";
  meta.textContent = `${composer}${arranger} — ${entry.year ?? "year unknown"} — ${entry.genre || ""}`;
  li.appendChild(meta);

  const license = document.createElement("div");
  license.className = "catalog-license";
  license.textContent = entry.pd_basis || entry.license || "";
  li.appendChild(license);

  if (entry.source_url) {
    const src = document.createElement("a");
    src.href = entry.source_url;
    src.target = "_blank";
    src.rel = "noopener";
    src.textContent = "source";
    src.className = "catalog-source-link";
    li.appendChild(src);
  }

  const controls = document.createElement("div");
  controls.className = "catalog-controls";

  if (entry.tune_file && tuneDataByFile[entry.tune_file]) {
    const btn = document.createElement("button");
    btn.textContent = "▶ Preview melody";
    btn.addEventListener("click", () => {
      if (activeStop) {
        activeStop();
        activeStop = null;
        btn.textContent = "▶ Preview melody";
        return;
      }
      btn.textContent = "■ Stop";
      activeStop = playSequence(tuneDataByFile[entry.tune_file], () => {
        btn.textContent = "▶ Preview melody";
        activeStop = null;
      });
    });
    controls.appendChild(btn);

    const note = document.createElement("span");
    note.className = "catalog-transcription-basis";
    note.textContent = entry.transcription_basis
      ? ` ${entry.transcription_basis}`
      : "";
    controls.appendChild(note);
  } else {
    const notYet = document.createElement("span");
    notYet.className = "catalog-not-transcribed";
    notYet.textContent = "Not yet transcribed — metadata only.";
    controls.appendChild(notYet);
  }

  li.appendChild(controls);
  return li;
}

async function init() {
  statusEl.textContent = "Loading catalog…";
  let catalog;
  try {
    const res = await fetch("../accompaniments/catalog.json");
    if (!res.ok) throw new Error(`catalog.json: ${res.status}`);
    catalog = await res.json();
  } catch (err) {
    statusEl.textContent = `Failed to load catalog: ${err.message}`;
    console.error(err);
    return;
  }

  const tunes = catalog.tunes;
  const withNotes = tunes.filter((t) => t.tune_file);
  const tuneDataByFile = {};
  await Promise.all(
    withNotes.map(async (entry) => {
      try {
        const res = await fetch(`../${entry.tune_file}`);
        if (!res.ok) throw new Error(`${entry.tune_file}: ${res.status}`);
        tuneDataByFile[entry.tune_file] = await res.json();
      } catch (err) {
        console.error(`Failed to load tune file for ${entry.id}`, err);
      }
    })
  );

  for (const entry of tunes) {
    listEl.appendChild(renderEntry(entry, tuneDataByFile));
  }

  statusEl.textContent =
    `${tunes.length} cataloged tunes — ${withNotes.length} with a real ` +
    `transcription you can preview, ${tunes.length - withNotes.length} ` +
    `metadata-only so far.`;
}

init();
