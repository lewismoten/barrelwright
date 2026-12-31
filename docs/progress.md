# Progress

Updated as work actually lands — not a roadmap, a status.

## Done (built, run, and verified this session)

- [x] Repo created on GitHub (`lewismoten/barrelwright`, working codename —
      not yet confirmed with Lewis).
- [x] IP/attribution policy established: nothing in this repo derives from
      any paid/proprietary plan set; physics and free sources only
      (`docs/research/sources.md`).
- [x] Research: precedents/history, pipe acoustics & scaling math, wind
      system (bellows/reservoir), self-playing organs & related mechanisms,
      and documented failure modes/lessons from public builder forums
      (5 files in `docs/research/`).
- [x] Design docs: overview/goals, configuration model, 16 build stages with
      per-stage test/jig, materials matrix (free/thrift, hardware,
      makerspace tiers per part), tuning & verification procedure
      (5 files in `docs/design/`).
- [x] Two jig designs written up: tuning jig, constant-pressure test rig
      (`jigs/`).
- [x] JSON Schema for the organ config + 3 example configs (cardboard,
      laser+plywood, MIDI).
- [x] `tools/pipe_scale`: real acoustics-based pipe scaling (open/stopped
      pipe resonance, geometric width scale, mouth/cut-up/foot-bore
      derivation) — **8/8 unit tests passing**, verified against the pitch
      formula directly.
- [x] `tools/pipe_scale/svg_export.py` + `cli.py`: generates a cut-list CSV,
      `pipes.json`, and a cuttable SVG per pipe (4 panels + foot + cap) —
      **run against all 3 example configs, output committed under
      `generated/pipes/`** and spot-checked by hand (A3 stopped pipe's SVG
      geometry, cut-up line position, and feed-bore box all correct).

## Active

- Nothing currently in progress between sessions — picking back up here next
  session with the items below.

## Not started

- [ ] Three.js viewer (`viewer/`) — not yet scaffolded.
- [ ] STL export for 3D-printed pipe/stopper parts (SVG only so far).
- [ ] `tools/` script for reservoir/bellows sizing (currently a manual
      calculation described in `docs/research/03-wind-system-bellows-
      reservoir.md`, not yet a script).
- [ ] Case/panel layout generator (width/clearance computed from the pipe
      table — described in `docs/design/02-build-stages.md`, not yet built).
- [ ] Crankshaft clearance-check script.
- [ ] Roll/barrel/MIDI program generator (the "swappable program reader"
      design is written up; no generator exists yet).
- [ ] Name confirmation with Lewis ("Barrelwright" is a working codename,
      collision-checked but not signed off).
- [ ] A physical prototype of even one pipe, to validate the voicing margin
      and cut-up formula against a real build, not just the physics.

## Known open questions worth flagging before going further

- The stopped→open transition at `stop_below_midi` currently produces a
  visible sounding-length jump (stopped pipes run roughly half the length of
  an open pipe at the same pitch) — see
  `generated/pipes/20-note-cardboard/cutlist.csv`, notes 62→64. This is
  acoustically correct but means the case's pipe bay has a step in required
  height right at that boundary. Worth deciding whether to smooth the
  transition (e.g. a short run of "half-stopped"/chimney pipes) or just
  design the case bay around the step — not yet decided.
