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
- A **live in-browser single-pipe SVG generator** (the "Live pipe SVG
  generator" panel below the 3D view): pick a note, a body material, and a
  separate lip/languid-edge material, and get an instantly-regenerated
  cuttable SVG with a download button — no server round-trip. This ports
  the physics/panel-layout logic to JS (`viewer/pipe_scale.js`,
  `viewer/svg_export.js`) rather than reimplementing it; see
  `docs/design/05-program-readers-and-roll-options.md`'s "Live in-browser
  single-pipe SVG generator" section for the full reasoning (especially
  the lip-material cut-up adjustment, which is a labeled rough assumption,
  not a sourced constant). The Python CLI (`tools/pipe_scale/cli.py`) is
  unaffected and remains the batch/offline path for a whole rank at once.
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
