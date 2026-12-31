# Barrelwright *(working codename — not yet finalized)*

An open, buildable **crank/barrel organ** you can assemble from an everyday
parts list: cardboard and duct tape at the cheap end, laser-cut plywood or
3D-printed parts at the sturdy end, your choice per part. Designed to be
built **in stages by more than one person at once**, verified at each stage
with a simple jig or test
rig, and light enough to strap to your chest or wheel on a small cart.

> Naming note: "Barrelwright" cleared a fast collision check (no same-field hit —
> see `docs/design/00-overview-and-goals.md#naming`) but hasn't been shown to Lewis
> for final sign-off. Treat it as the working name everywhere in this repo until
> confirmed.

## Why this exists

Hand-drawn hobby organ plans (mixed units, "thickness left to the builder,"
dimensions implied rather than stated) have historically led different
builders of the *same* design to end up with different, often poorly-matching
instruments — because people without precision tools fall back on their own
interpretation of an ambiguous measurement. That approach also assumed every
builder had the same workshop tools and materials available, which is less
true today. More people now have access to a laser cutter or 3D printer
through a public library makerspace than have a table saw — so this project's
answer is to make the **plans themselves unambiguous and machine-generated**:
every dimension comes from one config file and one calculation
(`docs/research/02-pipe-acoustics-and-scaling.md`), and the deliverable isn't
a drawing to interpret by eye, it's an exact SVG/STL/cut-list file a laser
cutter, 3D printer, or vinyl cutter runs directly — removing the
interpretation step that causes mismatched builds in the first place.

## What this is

A classic 20-note busker/crank organ (the "John Smith" and Carl Frei/Raffin/Stuber
lineage — see `docs/research/sources.md`) re-specified as a **configurable kit**:

- Choose how many pipes (8–32+) and which notes they play — a config file drives
  every downstream measurement.
- Choose, per part, whether you're cutting it on a laser, printing it on an FDM/resin
  printer, cutting vinyl for decals/gaskets, or just tracing a printed PDF onto
  cardboard with scissors and tape.
- Every stage (bellows → reservoir → pressure box → crank/drive train → pipes →
  panels → optional motor/MIDI) has its own **test jig** so you can verify that
  stage before moving to the next, and so several builders can work different
  stages in parallel and merge later.
- A three.js viewer shows the whole instrument exploded by stage, lets you orbit/
  pan/zoom, and will animate the assembly sequence once each stage has real
  geometry.

## Repo map

| Path | What's in it |
|---|---|
| `docs/research/` | Sourced research: barrel-organ history/precedents, pipe acoustics & scaling math, wind systems (bellows/reservoir), self-playing organs & related mechanisms (church organs, cuckoo clocks), and known failure modes/lessons from public builder forums |
| `docs/design/` | The actual design: configuration model, the 14+ build stages, the materials matrix, tuning/verification procedure |
| `docs/progress.md` | Truthful done/active/unstarted status — updated as work lands, not aspirational |
| `config/` | JSON schema for an organ build + example configs (20-note cardboard, 20-note laser+plywood, 26-note MIDI) |
| `tools/pipe_scale/` | Python tool: turns a note list into real pipe dimensions (acoustics-based) and exports a cut list + SVGs |
| `generated/` | Sample output of the tool for the example configs, committed so you can see it without running anything |
| `viewer/` | Static three.js viewer (no build step) — open `viewer/index.html` over a local server |
| `jigs/` | Tuning jig and constant-air-pressure test rig designs, for testing pipes/wind parts before the bellows exist |

## Quick start

```bash
cd tools/pipe_scale
python3 cli.py ../../config/examples/20-note-cardboard.json --out ../../generated/pipes/20-note-cardboard
```

This writes a `cutlist.csv`, `pipes.json`, and one SVG per pipe (4 flat panels +
foot/cap) sized for the notes in that config.

To view the organ:

```bash
cd viewer
python3 -m http.server 8070
# open http://localhost:8070
```

## License

MIT, for everything in this repository — code, docs, configs, jigs, and
generated output alike. See `LICENSE`. Chosen deliberately: anyone should be
able to take any part of this, fix a problem they find, and share their fix,
with no attribution or share-alike obligation to figure out first (see
`docs/research/sources.md` for why that matters here specifically).
