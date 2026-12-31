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

const pipeGroup = new THREE.Group();
scene.add(pipeGroup);

pipesToggle.addEventListener("change", () => {
  pipeGroup.visible = pipesToggle.checked;
});

// ---- audio preview: click a pipe, hear its computed frequency ----

let audioCtx = null;
function playTone(freqHz) {
  if (!audioCtx) {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  }
  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();
  osc.type = "sine";
  osc.frequency.value = freqHz;
  gain.gain.setValueAtTime(0.0001, audioCtx.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.25, audioCtx.currentTime + 0.02);
  gain.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + 0.5);
  osc.connect(gain).connect(audioCtx.destination);
  osc.start();
  osc.stop(audioCtx.currentTime + 0.52);
}

const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();

renderer.domElement.addEventListener("click", (event) => {
  pointer.x = (event.clientX / window.innerWidth) * 2 - 1;
  pointer.y = -(event.clientY / window.innerHeight) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObjects(pipeGroup.children, false);
  if (hits.length === 0) return;
  const pipe = hits[0].object.userData.pipe;
  if (!pipe) return;
  playTone(pipe.frequency_hz);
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
  for (const child of [...pipeGroup.children]) {
    child.geometry.dispose();
    child.material.dispose();
    pipeGroup.remove(child);
  }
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
    const d = p.depth_mm * MM_TO_M;
    const h = p.total_length_mm * MM_TO_M;

    const geom = new THREE.BoxGeometry(w, h, d);
    const color = p.stopped ? 0x8a6d3b : 0x4e7d9e;
    const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.8 });
    const mesh = new THREE.Mesh(geom, mat);
    mesh.position.set(x + w / 2, h / 2, 0);
    mesh.userData.pipe = p;
    pipeGroup.add(mesh);

    x += w + gapM;
  }

  statusEl.textContent =
    `${pipesJson.organ_name} — ${pipes.length} pipes loaded. Click a pipe to hear its pitch.`;
}

async function selectConfig(entry) {
  statusEl.textContent = `Loading ${entry.label}…`;
  try {
    const pipesJson = await loadPipes(entry);
    buildPipes(pipesJson);
  } catch (err) {
    statusEl.textContent = `Failed to load ${entry.label}: ${err.message}`;
    console.error(err);
  }

  if (entry.config_json) {
    try {
      const res = await fetch(entry.config_json);
      if (!res.ok) throw new Error(`${entry.config_json}: ${res.status}`);
      const organConfig = await res.json();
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

function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();
