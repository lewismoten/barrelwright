// app.js — Barrelwright three.js viewer.
//
// Loads generated/pipes/<config>/pipes.json and renders each pipe as a box
// sized to its real width/depth/total_length (meters, converted from the
// mm values pipe_scale computes). No geometry is faked for stages that
// don't have a generator yet (pressure box, bellows, case, drive train) —
// those are left as disabled checkboxes in index.html until real cut-file
// generators exist for them (tracked in docs/progress.md).

import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { setConfig as setGeneratorConfig } from "./generator.js";
import { playTone } from "./audio_preview.js";
import { setCurrentTarget } from "./target_pipe.js";

const statusEl = document.getElementById("status");
const selectEl = document.getElementById("config-select");
const pipesToggle = document.getElementById("stage-pipes");
const paneEl = document.getElementById("viewer-pane");

const MM_TO_M = 1 / 1000;

// ---- renderer / scene / camera ----
// Sized to #viewer-pane (a fixed-height box above the generator panel),
// not the whole window, so the 3D view and the live-generator panel below
// it don't fight over document height.

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x1b1d22);

const camera = new THREE.PerspectiveCamera(
  45,
  paneEl.clientWidth / paneEl.clientHeight,
  0.01,
  50
);
camera.position.set(0.6, 0.6, 1.2);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(paneEl.clientWidth, paneEl.clientHeight);
renderer.setPixelRatio(window.devicePixelRatio);
paneEl.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.target.set(0, 0.2, 0);

scene.add(new THREE.AmbientLight(0xffffff, 0.6));
const dir = new THREE.DirectionalLight(0xffffff, 0.8);
dir.position.set(1, 2, 1);
scene.add(dir);

const grid = new THREE.GridHelper(2, 20, 0x444444, 0x2a2a2e);
scene.add(grid);

window.addEventListener("resize", () => {
  camera.aspect = paneEl.clientWidth / paneEl.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(paneEl.clientWidth, paneEl.clientHeight);
});

// ---- pipe group ----
//
// Two parallel groups per the raycasting fix above: pipeVisualGroup holds
// the actual wall meshes a viewer sees (so a pipe can be a hollow shell
// with a mouth opening, not one solid box); pipeHitGroup holds one
// invisible full-bounding-box mesh per pipe carrying userData.pipe, which
// is what the click handler actually raycasts against (cheap, reliable,
// and doesn't care how many wall panels the visual side is built from).

const pipeVisualGroup = new THREE.Group();
const pipeHitGroup = new THREE.Group();
scene.add(pipeVisualGroup);
scene.add(pipeHitGroup);

// ---- tune/roll preview player support ----
//
// Keyed by midi_note for the currently-loaded config only (rebuilt every
// selectConfig()/buildPipes() call). pipeMatByMidi lets library.js (the
// tune player) flash the real pipe mesh's material while its note sounds;
// pipeDataByMidi lets it use the pipe's own real computed frequency_hz
// (from tools/pipe_scale's acoustics, not a generic equal-tempered
// formula) instead of guessing. Exported below as getPipeFrequency/
// highlightPipe/hasPipe/switchToViewerTab/setStatusLine — the tune player
// never reaches into three.js objects directly.
const pipeMatByMidi = new Map();
const pipeDataByMidi = new Map();

pipesToggle.addEventListener("change", () => {
  pipeVisualGroup.visible = pipesToggle.checked;
  pipeHitGroup.visible = pipesToggle.checked;
});

// ---- audio preview: click a pipe, hear its computed frequency ----

const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();

renderer.domElement.addEventListener("click", (event) => {
  // Bug fix: this used to normalize against window.innerWidth/innerHeight,
  // but the renderer is sized to #viewer-pane, not the full window (the
  // tabbed layout means the pane isn't flush with the window edges) — so
  // clicks resolved to the wrong NDC coordinates and the raycaster hit
  // whichever pipe that wrong math landed on ("random sounds" when
  // clicking). Fixed by normalizing against the canvas's own bounding
  // rect instead.
  const rect = renderer.domElement.getBoundingClientRect();
  pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObjects(pipeHitGroup.children, false);
  if (hits.length === 0) return;
  const pipe = hits[0].object.userData.pipe;
  if (!pipe) return;
  playTone(pipe.frequency_hz);
  setCurrentTarget({
    frequency_hz: pipe.frequency_hz,
    note_name: pipe.note_name,
    midi_note: pipe.midi_note,
    source: "3D view",
  });
  statusEl.textContent =
    `${pipe.note_name} (MIDI ${pipe.midi_note}) — ${pipe.frequency_hz} Hz, ` +
    `${pipe.cap_or_open}, total length ${pipe.total_length_mm} mm`;
});

// ---- loading configs ----

async function loadManifest() {
  const res = await fetch("manifest.json");
  if (!res.ok) throw new Error(`manifest.json: ${res.status}`);
  return res.json();
}

async function loadPipes(entry) {
  const res = await fetch(entry.pipes_json);
  if (!res.ok) throw new Error(`${entry.pipes_json}: ${res.status}`);
  return res.json();
}

function clearPipeGroup() {
  for (const child of [...pipeVisualGroup.children]) {
    child.traverse((obj) => {
      if (obj.isMesh) {
        obj.geometry.dispose();
        obj.material.dispose();
      }
    });
    pipeVisualGroup.remove(child);
  }
  for (const child of [...pipeHitGroup.children]) {
    child.geometry.dispose();
    child.material.dispose();
    pipeHitGroup.remove(child);
  }
  pipeMatByMidi.clear();
  pipeDataByMidi.clear();
}

// Builds a hollow-walled pipe instead of one solid box, using the fields
// pipe_scale already computes (mouth_width_mm, cutup_mm, stopped) so the
// mouth opening and stopped/open cap are real, not decorative. Two things
// here are honestly approximate rather than measured: the visual wall
// thickness (pipes.json doesn't carry a material-thickness field yet —
// that lives in the generator's material-tier config, not this JSON) and
// the foot height below the mouth (this project doesn't model foot/toe
// length separately from the sounding body yet). Both are flagged below
// rather than presented as computed dimensions.
function buildPipeMesh(p) {
  const group = new THREE.Group();
  const w = p.width_mm * MM_TO_M;
  const d = p.depth_mm * MM_TO_M;
  const h = p.total_length_mm * MM_TO_M;
  const mouthW = (p.mouth_width_mm ?? p.width_mm) * MM_TO_M;
  const mouthH = (p.cutup_mm ?? p.width_mm * 0.25) * MM_TO_M;

  // Visual-only approximations, not computed dimensions (see comment above).
  const wallT = Math.max(0.003, Math.min(0.008, w * 0.08));
  const footH = Math.max(0.015, Math.min(h * 0.12, 0.03));
  const mouthBottom = Math.min(footH, Math.max(0, h - mouthH - wallT));
  const mouthTop = Math.min(h, mouthBottom + mouthH);

  const color = p.stopped ? 0x8a6d3b : 0x4e7d9e;
  const mat = new THREE.MeshStandardMaterial({
    color,
    roughness: 0.8,
    side: THREE.DoubleSide,
  });

  const addWall = (sizeX, sizeY, sizeZ, cx, cy, cz) => {
    const geom = new THREE.BoxGeometry(sizeX, sizeY, sizeZ);
    const mesh = new THREE.Mesh(geom, mat);
    mesh.position.set(cx, cy, cz);
    group.add(mesh);
  };

  // Left / right side walls: full height, thin.
  addWall(wallT, h, d, -w / 2 + wallT / 2, h / 2, 0);
  addWall(wallT, h, d, w / 2 - wallT / 2, h / 2, 0);
  // Back wall: full height, thin.
  addWall(w - 2 * wallT, h, wallT, 0, h / 2, -d / 2 + wallT / 2);
  // Front wall: split below/above the mouth opening so the mouth is a
  // real gap you can see into, not a painted rectangle.
  if (mouthBottom > wallT) {
    addWall(mouthW, mouthBottom, wallT, 0, mouthBottom / 2, d / 2 - wallT / 2);
  }
  if (h - mouthTop > wallT) {
    addWall(mouthW, h - mouthTop, wallT, 0, mouthTop + (h - mouthTop) / 2, d / 2 - wallT / 2);
  }
  // Cap: stopped pipes get a flat top plate; open pipes stay open so the
  // hollow interior is visible straight down the top — that's the real
  // visual difference between "stopped" and "open" this view is meant to
  // show, matching p.cap_or_open.
  if (p.stopped) {
    addWall(w, wallT, d, 0, h - wallT / 2, 0);
  }

  // One invisible full-bounding-box hit target, added to the parallel
  // pipeHitGroup (not this visual group) — see the comment above
  // pipeVisualGroup/pipeHitGroup for why clicking needs this separate
  // simple box instead of raycasting the individual wall panels.
  const hitGeom = new THREE.BoxGeometry(w, h, d);
  const hitMat = new THREE.MeshBasicMaterial({ visible: false });
  const hitMesh = new THREE.Mesh(hitGeom, hitMat);
  hitMesh.position.set(0, h / 2, 0);
  hitMesh.userData.pipe = p;

  return { visual: group, hit: hitMesh, mat };
}

function buildPipes(pipesJson) {
  clearPipeGroup();
  const pipes = pipesJson.pipes;

  // Lay pipes side by side along X, each on the ground plane (y=0 base),
  // spaced by its own width plus a small gap, centered as a group.
  const gapM = 0.01;
  let totalWidth = 0;
  for (const p of pipes) totalWidth += p.width_mm * MM_TO_M + gapM;
  let x = -totalWidth / 2;

  for (const p of pipes) {
    const w = p.width_mm * MM_TO_M;
    const { visual, hit, mat } = buildPipeMesh(p);
    visual.position.set(x + w / 2, 0, 0);
    hit.position.x += x + w / 2;
    pipeVisualGroup.add(visual);
    pipeHitGroup.add(hit);
    pipeMatByMidi.set(p.midi_note, mat);
    pipeDataByMidi.set(p.midi_note, p);
    x += w + gapM;
  }

  statusEl.textContent =
    `${pipesJson.organ_name} — ${pipes.length} pipes loaded. Click a pipe to hear its pitch.`;
}

// Generation counter so an overlapping/stale selectConfig() call (e.g. the
// browser replaying a previously-selected <select> value on reload, or a
// user clicking the dropdown again before the first load finished) can't
// clobber pipeHitGroup mid-rebuild while a click is reading it — without
// this, a click landing during that window could raycast against a
// half-disposed hit group and resolve to an unrelated pipe, which is
// exactly what "random sounds when clicking" turned out to trace back to
// in testing.
let loadGeneration = 0;

async function selectConfig(entry) {
  const myGeneration = ++loadGeneration;
  statusEl.textContent = `Loading ${entry.label}…`;
  try {
    const pipesJson = await loadPipes(entry);
    if (myGeneration !== loadGeneration) return; // superseded mid-flight
    buildPipes(pipesJson);
  } catch (err) {
    if (myGeneration !== loadGeneration) return;
    statusEl.textContent = `Failed to load ${entry.label}: ${err.message}`;
    console.error(err);
  }

  if (entry.config_json) {
    try {
      const res = await fetch(entry.config_json);
      if (!res.ok) throw new Error(`${entry.config_json}: ${res.status}`);
      const organConfig = await res.json();
      if (myGeneration !== loadGeneration) return; // superseded mid-flight
      setGeneratorConfig(organConfig, entry.label);
    } catch (err) {
      console.error("Live generator: failed to load source config", err);
    }
  } else {
    console.warn(`No source config_json for ${entry.id} — live generator left unset.`);
  }
}

async function init() {
  let manifest;
  try {
    manifest = await loadManifest();
  } catch (err) {
    statusEl.textContent =
      "Failed to load manifest.json — run viewer/generate_manifest.py.";
    console.error(err);
    return;
  }

  if (manifest.length === 0) {
    statusEl.textContent =
      "No generated configs found. Run tools/pipe_scale/cli.py, then " +
      "viewer/generate_manifest.py.";
    return;
  }

  for (const entry of manifest) {
    const opt = document.createElement("option");
    opt.value = entry.id;
    opt.textContent = `${entry.label} (${entry.pipe_count} pipes)`;
    selectEl.appendChild(opt);
  }

  selectEl.addEventListener("change", () => {
    const entry = manifest.find((m) => m.id === selectEl.value);
    if (entry) selectConfig(entry);
  });

  await selectConfig(manifest[0]);
}

init();

// ---- exports for the tune/roll preview player (viewer/library.js) ----
//
// This viewer already had "click one pipe, hear its pitch" (above). The
// full tune/roll player lives in library.js because that's where the
// catalog's real note-sequence data already loads (bbd88cc); rather than
// re-fetch pipes.json a second time there, library.js asks THIS module
// for the real per-pipe frequency of the config currently loaded here and
// drives a highlight on the real mesh, so "3D Viewer" and "Library" stay
// in sync without a second copy of the pipe data.

// Real pipe frequency for a MIDI note in the CURRENTLY LOADED config, or
// null if that note has no pipe in this config (per docs/progress.md's
// honest coverage note — not every catalog tune's notes fit every scale).
export function getPipeFrequency(midiNote) {
  const p = pipeDataByMidi.get(midiNote);
  return p ? p.frequency_hz : null;
}

export function hasPipe(midiNote) {
  return pipeDataByMidi.has(midiNote);
}

// Flashes (on=true) or restores (on=false) the real pipe mesh's material
// so the currently-sounding note is visible in the 3D view, not just
// audible. No-op (returns false) if this config has no pipe for that note.
export function highlightPipe(midiNote, on) {
  const mat = pipeMatByMidi.get(midiNote);
  if (!mat) return false;
  if (on) {
    if (mat.userData._origColorHex === undefined) {
      mat.userData._origColorHex = mat.color.getHex();
    }
    mat.color.setHex(0xffd34d);
    mat.emissive.setHex(0x553300);
  } else {
    if (mat.userData._origColorHex !== undefined) {
      mat.color.setHex(mat.userData._origColorHex);
    }
    mat.emissive.setHex(0x000000);
  }
  return true;
}

export function switchToViewerTab() {
  document.querySelector('#tabs button[data-tab="tab-viewer"]')?.click();
}

export function setStatusLine(text) {
  statusEl.textContent = text;
}

function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();
