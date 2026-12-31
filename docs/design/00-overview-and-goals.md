# Overview and goals

## Naming

Working codename: **Barrelwright** (see root `README.md` and
`docs/research/sources.md`'s naming-check section). Not yet confirmed with
Lewis as final — every doc should keep calling it a working codename until he
signs off.

## The problem this project solves

Lewis paid for a commercial 20-note organ plan set and found it unusable —
and that experience is consistent with a large body of public builder
commentary (`docs/research/05-known-failure-modes-and-lessons.md`): freehand,
mixed-unit, "cut to fit" paper plans cause different builders of the *same*
nominal design to end up with different, often malfunctioning instruments,
because every ambiguous dimension becomes a personal interpretation. That
approach also assumed every builder had the same well-equipped wood shop,
which is less true today than access to a laser cutter or 3D printer through
a public library makerspace.

## Goals, in priority order

1. **Unambiguous, machine-generated plans.** One config file drives one set
   of formulas (`docs/research/02-pipe-acoustics-and-scaling.md`) which
   produces exact vector/solid files — never a hand-interpreted drawing.
2. **Configurable scope.** Note count and note selection are config values,
   not fixed at 20; every stage past pipe-scaling (bellows/reservoir sizing,
   case layout) derives its own dimensions from whatever note list was chosen.
3. **Material choice per part, not per instrument.** Every part has at least
   a free/thrift tier and a makerspace (laser/3D-print) tier — see
   `03-materials-matrix.md`.
4. **Buildable in independently-testable stages**, so more than one person
   can work different stages at once and merge later, and so a leak or a flat
   pipe is caught at the stage that caused it, not after final assembly — see
   `02-build-stages.md` and `04-tuning-and-verification.md`.
5. **Serviceable pipes.** Any pipe can be pulled for tuning, inspection, or
   replacement without disturbing its neighbors — see the pipe-rack design in
   `02-build-stages.md`.
6. **Light enough to wear or cart.** Target total assembled weight and a
   chest-strap or small-cart mounting point are config-aware constraints, not
   an afterthought bolted on at the end.
7. **A three.js viewer** that shows the real generated geometry per stage,
   lets you orbit/pan/zoom, and (once enough stages have real geometry) can
   animate the assembly sequence.

## Non-goals for the base kit (tracked as future stages)

- A moving conductor figure, percussion (xylophone/triangle/drum), and a
  pull-stop rank selector are real, well-understood additions (see
  `docs/research/04-self-playing-organs-and-related-mechanisms.md`) that are
  deliberately **not** part of the required build stages, so the fool-proof
  core doesn't inherit their part count and timing-alignment work. They're
  recorded in `02-build-stages.md`'s "future stages" section so the air-path
  and program-reader design doesn't accidentally foreclose them.
- MIDI playback/controller and a motor mount **are** part of the base stage
  list, but explicitly optional — the base kit is barrel/crank-driven and
  works with neither installed.

## How to read the rest of this repo

Research (`docs/research/`) → design (`docs/design/`, this folder) → config
schema (`config/`) → the actual generator (`tools/pipe_scale/`) → generated
output (`generated/`) → viewer (`viewer/`). Each layer only depends on the
one before it; nothing in `tools/` or `viewer/` encodes a specific note count
or material choice — those all come from a config file.
