// generator.js — live, in-browser single-pipe SVG generator.
//
// The browser-based counterpart to "preview before you cut"
// (docs/design/05-program-readers-and-roll-options.md): regenerates a
// pipe's cuttable SVG instantly as the builder changes note, body
// material, or lip material — no server round trip, download via a Blob
// object URL. Uses pipe_scale.js (ported physics) and svg_export.js
// (ported + extended panel layout). The Python CLI
// (tools/pipe_scale/cli.py) is unaffected and remains the batch/offline
// path for generating a whole rank of pipes at once.

import { computePipe } from "./pipe_scale.js";
import { pipePanelsSvg, pipeNetSvg, BODY_MATERIALS, LIP_MATERIALS, windwayShimSvg, hoseCollarSvg } from "./svg_export.js";
import { setCurrentTarget } from "./target_pipe.js";

const noteSelect = document.getElementById("gen-note-select");
const freeMidiInput = document.getElementById("gen-free-midi");
const bodySelect = document.getElementById("gen-body-material");
const lipSelect = document.getElementById("gen-lip-material");
const jointSelect = document.getElementById("gen-joint-style");
const engraveFootNote = document.getElementById("gen-engrave-foot-note");
const engraveFlourish = document.getElementById("gen-engrave-flourish");
const engraveBackId = document.getElementById("gen-engrave-back-id");
const engraveJointMarks = document.getElementById("gen-engrave-joint-marks");
const summaryEl = document.getElementById("gen-summary");
const previewEl = document.getElementById("gen-preview");
const downloadBtn = document.getElementById("gen-download");
const configLabelEl = document.getElementById("gen-config-label");

let currentConfig = null; // the loaded organ-config JSON (notes + scale)
let currentSvg = "";
let currentFilename = "pipe.svg";

for (const [key, mat] of Object.entries(BODY_MATERIALS)) {
  const opt = document.createElement("option");
  opt.value = key;
  opt.textContent = mat.label;
  bodySelect.appendChild(opt);
}
for (const [key, mat] of Object.entries(LIP_MATERIALS)) {
  const opt = document.createElement("option");
  opt.value = key;
  opt.textContent = mat.label;
  lipSelect.appendChild(opt);
}

export function setConfig(organConfig, label) {
  currentConfig = organConfig;
  configLabelEl.textContent = label;

  noteSelect.innerHTML = "";
  const notes = [...organConfig.notes].sort((a, b) => a - b);
  for (const n of notes) {
    const opt = document.createElement("option");
    opt.value = String(n);
    opt.textContent = `MIDI ${n}`;
    noteSelect.appendChild(opt);
  }
  // Pick a body-material tier that defaults to the one in the config, if any.
  const materialsCfg = organConfig.materials || {};
  const defaultBodyTier = materialsCfg.pipe_body_bass || materialsCfg.pipe_body_treble || "trash";
  if (BODY_MATERIALS[defaultBodyTier]) bodySelect.value = defaultBodyTier;

  regenerate();
}

function resolveNote() {
  const freeVal = freeMidiInput.value.trim();
  if (freeVal !== "") {
    const n = parseInt(freeVal, 10);
    if (!Number.isNaN(n)) return n;
  }
  return parseInt(noteSelect.value, 10);
}

function regenerate() {
  if (!currentConfig) return;
  const note = resolveNote();
  if (Number.isNaN(note)) return;

  const notes = currentConfig.notes;
  const cfg = currentConfig.scale;
  const lipKey = lipSelect.value || "hardwood";
  const lip = LIP_MATERIALS[lipKey];

  // Compute once at the stock cut-up to get mouth_width, then again with
  // the lip-material-adjusted cut-up (see svg_export.js's header comment
  // for why this is a labeled rough factor, not a sourced constant).
  const basePipe = computePipe(note, notes, cfg);
  const adjustedCutup = basePipe.mouth_width_mm * cfg.cutup_fraction * lip.factor;
  const pipe = computePipe(note, notes, cfg, adjustedCutup);

  const bodyKey = bodySelect.value || "trash";
  const isMakerspace = bodyKey === "makerspace";
  jointSelect.disabled = !isMakerspace;
  if (!isMakerspace) jointSelect.value = "straight";

  const engrave = {
    footNote: engraveFootNote.checked,
    frontFlourish: engraveFlourish.checked,
    backId: engraveBackId.checked,
    jointMarks: engraveJointMarks.checked,
  };
  // Cardboard/trash tier gets the folded-net layout (one seam, fold-in
  // base flaps) instead of the rigid multi-panel layout — see
  // docs/design/03-materials-matrix.md and svg_export.js's netLayout/
  // pipeNetSvg header comment for why.
  const isNetLayout = bodyKey === "trash";
  const joints = { style: jointSelect.value || "straight" };
  const svg = isNetLayout
    ? pipeNetSvg(pipe, engrave)
    : pipePanelsSvg(pipe, bodyKey, lipKey, engrave, joints);

  currentSvg = svg;
  currentFilename = `${String(pipe.midi_note).padStart(3, "0")}_${pipe.note_name}_${bodyKey}_${lipKey}.svg`;

  // Safe: `svg` is built entirely by pipePanelsSvg() from numeric pipe
  // geometry and this file's own fixed material-label strings — no
  // user-supplied or externally-fetched text ever reaches this markup.
  previewEl.innerHTML = svg;
  summaryEl.textContent =
    `${pipe.note_name} (MIDI ${pipe.midi_note}, ${pipe.frequency_hz} Hz, ${pipe.cap_or_open}) — ` +
    `width ${pipe.width_mm}mm, cut-up ${pipe.cutup_mm}mm (lip factor x${lip.factor}), ` +
    `total length ${pipe.total_length_mm}mm, feed bore ${pipe.foot_bore_mm}mm, ` +
    `windway gap ${pipe.windway_gap_mm}mm. Separate parts (windway shim, hose collar) ` +
    `are generated alongside the main panel SVG when you download.`;

  setCurrentTarget({
    frequency_hz: pipe.frequency_hz,
    note_name: pipe.note_name,
    midi_note: pipe.midi_note,
    source: "generator panel",
  });

  currentPipeForParts = pipe;
  downloadBtn.disabled = false;
}

let currentPipeForParts = null;

noteSelect.addEventListener("change", regenerate);
freeMidiInput.addEventListener("input", regenerate);
bodySelect.addEventListener("change", regenerate);
lipSelect.addEventListener("change", regenerate);
jointSelect.addEventListener("change", regenerate);
engraveFootNote.addEventListener("change", regenerate);
engraveFlourish.addEventListener("change", regenerate);
engraveBackId.addEventListener("change", regenerate);
engraveJointMarks.addEventListener("change", regenerate);

downloadBtn.addEventListener("click", () => {
  const blob = new Blob([currentSvg], { type: "image/svg+xml" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = currentFilename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);

  if (currentPipeForParts) {
    const shimBlob = new Blob([windwayShimSvg(currentPipeForParts)], { type: "image/svg+xml" });
    const shimUrl = URL.createObjectURL(shimBlob);
    const shimA = document.createElement("a");
    shimA.href = shimUrl;
    shimA.download = currentFilename.replace(".svg", "_windway_shim.svg");
    document.body.appendChild(shimA);
    shimA.click();
    shimA.remove();
    URL.revokeObjectURL(shimUrl);

    const collarBlob = new Blob([hoseCollarSvg(currentPipeForParts)], { type: "image/svg+xml" });
    const collarUrl = URL.createObjectURL(collarBlob);
    const collarA = document.createElement("a");
    collarA.href = collarUrl;
    collarA.download = currentFilename.replace(".svg", "_hose_collar.svg");
    document.body.appendChild(collarA);
    collarA.click();
    collarA.remove();
    URL.revokeObjectURL(collarUrl);
  }
});
