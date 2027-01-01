# Barrelwright viewer

A static, no-build-step three.js viewer for the generated pipe geometry.
Loads `three` and `OrbitControls` straight from a CDN via an import map —
no npm, no bundler.

## Run it

Serve from the **repo root** (not from inside `viewer/`), since the page
fetches pipe data from `../generated/pipes/...` — Python's `http.server`
refuses to serve paths above its own root, so `cd` one level too high and
it 404s:

```sh
cd barrelwright   # repo root
python3 -m http.server 8077
```

Then open `http://localhost:8077/viewer/`.

## Layout: three tabs, not one long scroll

The page is a tabbed app shell (header + a 3-tab nav), not a single
scrolling page — **3D Viewer**, **Part Generator**, and **Tuner** are each
their own section, exactly one visible at a time. This replaced an earlier
layout that stacked all three vertically with no visual separation (3D
view, then the generator controls, then the tuner at the very bottom with
no heading hierarchy to tell them apart). Switching tabs is a pure CSS
`display` toggle driven by a small inline script — nothing is removed from
the DOM, so every control keeps its state across tab switches: the
generator's last-picked note/material/SVG preview stays rendered, and the
tuner keeps listening (if started) even while its tab isn't the active one.
The one thing that needs explicit handling is the 3D pane's canvas sizing
(it reads its own `clientWidth`/`clientHeight`, which is 0 while its tab is
hidden) — switching back to the 3D Viewer tab dispatches a `resize` event
so `app.js`'s existing resize handler recomputes the canvas/camera
correctly.

## What it does

- Reads `viewer/manifest.json` (a list of the generated configs under
  `generated/pipes/`) to populate the config dropdown.
- Loads the selected config's `pipes.json` and renders each pipe as a box
  sized to its real `width_mm` / `depth_mm` / `total_length_mm` (converted
  mm → meters). Stopped pipes are tinted differently from open pipes.
- Orbit/pan/zoom via `OrbitControls`.
- Click a pipe to play its `frequency_hz` as a ~0.5s sine tone through the
  WebAudio API — a first step toward the "preview before cut" player
  described in `docs/design/05-program-readers-and-roll-options.md`
  (that doc wants a full tune/roll preview; this is just the
  one-pipe-at-a-time building block it'll be built on).
- A stage-visibility panel with one real toggle (Pipes) and four disabled
  TODO rows (pressure box, bellows/reservoir, case/panels, crank/drive
  train) — those stages have no cut-file generator yet
  (`tools/pipe_scale` only emits pipes so far), so the viewer deliberately
  shows nothing for them rather than faking placeholder geometry.
- A **live in-browser single-pipe SVG generator** (the "Part Generator"
  tab): pick a note, a body material, and a
  separate lip/languid-edge material, and get an instantly-regenerated
  cuttable SVG with a download button — no server round-trip. This ports
  the physics/panel-layout logic to JS (`viewer/pipe_scale.js`,
  `viewer/svg_export.js`) rather than reimplementing it; see
  `docs/design/05-program-readers-and-roll-options.md`'s "Live in-browser
  single-pipe SVG generator" section for the full reasoning (especially
  the lip-material cut-up adjustment, which is a labeled rough assumption,
  not a sourced constant). The Python CLI (`tools/pipe_scale/cli.py`) is
  unaffected and remains the batch/offline path for a whole rank at once.
  Picking the **cardboard/trash body-material tier** switches the
  generated SVG to a folded-net layout (`pipeNetSvg`/`netLayout` in
  `viewer/svg_export.js`) instead of the rigid multi-panel layout used by
  the hardware/makerspace tiers — one piece with fold lines, a single
  glue/tape seam, and fold-in base flaps, matching how cardboard is
  actually built (see `docs/design/03-materials-matrix.md` and
  `tools/pipe_scale/svg_export.py`'s matching Python implementation).
- A **browser-based tuner** (`viewer/tuner.js`): a "Play reference tone"
  button plus a mic-based live pitch detector (dependency-free
  autocorrelation on an `AnalyserNode` buffer), displaying detected Hz,
  nearest note, and cents sharp/flat from whichever pipe you last selected
  (3D view click or generator-panel note) — the in-browser version of the
  "cheap electronic tuner" `docs/design/04-tuning-and-verification.md` and
  `jigs/tuning-jig.md` already recommend. Mic access is only requested when
  you click "Start tuner," never on page load.

## Regenerating the manifest

Run this after generating a new config with `tools/pipe_scale/cli.py`:

```sh
cd viewer
python3 generate_manifest.py
```

It scans `generated/pipes/*/pipes.json` and rewrites `manifest.json`.

## Known limits (not yet built)

- No assembly-sequence animation — only the pipes stage has real geometry
  to animate.
- No full tune/roll playback, only single-pipe click-to-preview.
- Pipes are laid out side by side on a flat line, not in the pipe rack's
  actual rack geometry (no rack generator exists yet either).
