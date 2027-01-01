# Case and base generator

Implements `docs/design/02-build-stages.md` stage 13 (base and wood panels),
stage 14 (straps/cart mount note), and stage 15 (motor mount, optional).
Generator: `tools/case_layout/layout.py` + `cli.py` + `svg_export.py`.

## What it consumes

A `pipes.json` file produced by `tools/pipe_scale/cli.py` (see that tool's
docstring for the schema) — `notes`, per-note `width_mm`/`depth_mm`/
`total_length_mm`/`stopped`. Nothing here is a fixed assumed size; per stage
13's own text, that's exactly how the reference design's "bass pipes don't
fit" problem happened (`docs/research/05-known-failure-modes-and-lessons.md`
item 6).

## Pipe-bay layout algorithm

1. **Group pipes into contiguous stopped/open runs**, in pitch order (the
   order `pipe_scale.compute_rank` already produces). This is the direct
   answer to `docs/progress.md`'s "Known open questions" entry: a stopped
   pipe runs roughly half the sounding length of an open pipe at the same
   pitch, so the stopped→open boundary is a real, visible jump in required
   case height, not a smooth curve. Rather than forcing the *whole* bay up
   to the tallest (open) pipe's height, **the bay is stepped**: each
   contiguous run gets its own height allowance. A 20-note config with the
   default `stop_below_midi` split typically shows a 100-140mm step at the
   boundary (see `generated/case/*/case_footprint.json`'s
   `pipe_bay.height_step_mm` for the exact number per config) — case height
   only needs to be that tall over the open-pipe section, not the whole
   case width.
2. **Each region's width** = sum of its pipes' `width_mm` + a clearance gap
   between every adjacent pair (`PIPE_CLEARANCE_MM`, 6mm) so, per stage 2's
   own test ("confirm none touch, confirm each lifts out one-handed"),
   pipes never touch and there's room to lift one straight out.
3. **Each region's depth** = its tallest pipe's `depth_mm` + a wall
   clearance (`WALL_CLEARANCE_MM`, 12mm) for the feed hose loop and
   lift-out clearance at the back.
4. **Each region's height** = its tallest pipe's *effective* height +
   headroom (`HEADROOM_MM`, 15mm) for hose dressing above the pipe top.
   "Effective height" usually equals `total_length_mm`, but see the next
   section for the bent-pipe case.
5. **Overall bay width** = sum of all region widths + a clearance gap
   between regions. **Overall bay depth/height** = the max across regions
   (the side panels have to be as deep/tall as the tallest/deepest region
   somewhere in the case).

## Bent pipes reduce required case height (forward-looking, not yet live)

`tools/pipe_scale` does not generate bend data yet
(`docs/design/07-bent-pipes-compact-footprint.md`, "not yet built," tracked
in `docs/progress.md`). But the whole *point* of a bend is fitting a long
bass pipe into a shorter case, so `case_layout.layout.effective_pipe_height_mm`
is written to already honor two forward-looking optional fields on a pipe
dict — `bend_angle_deg` and `bend_position_mm` (distance from the foot to
the single bend) — so the case generator doesn't need a second rewrite once
bend support lands in `pipe_scale`. The model: the straight run up to the
bend counts in full; the run past the bend is projected by `cos(bend_angle)`
off true vertical (a 90° bend means that remaining run now points
horizontal, contributing ~0 extra case height; a 45° bend contributes
`cos(45°) ≈ 0.71` of its own length). This is a simple geometric projection,
not the acoustic-shortening correction in `07-bent-pipes-compact-footprint.md`
(that changes the pipe's *sounding* length; this changes its *physical
footprint*) — the two are independent and both apply once bends are real.
Verified in `tests/test_layout.py`
(`test_bent_pipe_config_reduces_required_case_height`,
`test_90_degree_bend_drops_height_to_just_the_straight_run`).

## Panel dimensions

A simple rectangular box case: **base**, **left side**, **right side**,
**front**, **back**, plus a separate **pressure-box lid** (stage 6:
"removable, with a clear inspection window" — sized to the pressure-box
bay's footprint, not the whole case, since the pipe bay is serviced through
the pipe rack, not the lid).

- Case width = pipe-bay total width + pressure-box bay width + clearance.
  The pipe bay and pressure box are laid out side by side.
- Case depth/height = the larger of the pipe bay's and pressure box's own
  depth/height + 2x panel thickness (walls on both sides).
- **Pressure-box bay is currently a placeholder** (`PressureBoxBay`
  dataclass, CLI flags `--pressure-box-w/-d/-h`) because the pressure-box
  generator itself doesn't exist yet (`docs/progress.md`). Defaults
  (150x120x80mm) are a reasonable placeholder size for a 20-note config's
  valve/tracker box, not computed from real pressure-box geometry — replace
  with real numbers once that generator exists.

## Panel thickness by material tier

Per `docs/design/03-materials-matrix.md`'s "Base/case panels" row:

| Tier | Joint method | Default stock thickness |
|---|---|---|
| trash | Glued straight (butt) corner joints, heavy cardboard/foamboard, laminated ribs for stiffness | 4mm |
| hardware | Butt-jointed and screwed | 12mm (1/2in plywood, per the matrix) |
| makerspace | Laser-cut finger joints | 6mm |

These are typical on-hand stock, not computed minimums — `cli.py --kerf`
and the footprint JSON's `thickness_mm` are overridable per a builder's
actual material.

## Structural sizing: when a panel needs a center brace

A thin, wide case panel (especially the base, spanning the full case width)
can sag or flex under its own weight plus the pipe rack's point loads. We
adapt a **span-to-thickness ratio threshold from general plywood shelf-span
practice**, not a project-specific calculation (no organ-case-specific span
table exists in the public sources we're allowed to use — see
`docs/research/sources.md`'s IP policy):

- Plywood shelf span data (APA PDS-2020 minimum design-stiffness values, as
  summarized in a plywood shelf-span chart) shows a 3/4in (19mm) panel under
  a light ~10 psf load spanning roughly 37in (940mm) long-term before sag
  exceeds the common cabinetry sag limit of span/240 — about a **49:1**
  span:thickness ratio. At a heavier 25 psf load the same panel only reaches
  about 27-30in (685-760mm), closer to **36-40:1**.
- We use **40:1** (`BRACE_SPAN_RATIO_LIMIT` in `layout.py`) as a
  conservative single threshold for case panels, reasoning from the
  heavier-load end of that range: case panels carry point loads from the
  pipe rack, hose routing, and handle/crank hardware, not a uniform light
  shelf load, so the more conservative ratio is the safer one to standardize
  on. **This is adapted general-practice guidance, explicitly not a
  case-specific engineering calculation** — a real prototype build (still
  not done, see `docs/progress.md`) is the actual verification.
- `needs_center_brace(span_mm, thickness_mm)` flags any panel whose longer
  dimension, divided by its thickness, exceeds 40:1, and the generated SVG
  draws a dashed green centerline with the reason text directly on the
  panel (see `generated/case/*/svg/*.svg`). Every example config's
  case-width-spanning panels (base, front, back) currently trip this at
  every tier, which is expected for a ~850-1000mm-wide 20-26-note case —
  the fix is a glued-in center divider/rib at that line, which the base
  also benefits from as a pipe-rack mounting rail.

## Motor mount (optional, additive)

Per `docs/design/00-overview-and-goals.md`'s non-goals framing ("MIDI
playback/controller and a motor mount **are** part of the base stage list,
but explicitly optional — the base kit is barrel/crank-driven and works with
neither installed") and stage 15: a simple generic plate (100x80mm default),
generated only with `--motor-mount`, filename suffixed `_OPTIONAL` so it's
unmistakable in a parts pile. Verified in `tests/test_layout.py`
(`test_motor_mount_is_optional_and_additive`) that requesting it never
changes the required case dimensions — it's bolted on beside the
crankshaft, not load-bearing for anything else. The bolt pattern itself is
left undrilled; a builder matches it to their actual motor
(`docs/design/03-materials-matrix.md`'s "Motor mount (optional)" row: "3D-
printed mount matched to a specific motor's bolt pattern" at the makerspace
tier, a hardware-store bracket at the hardware tier, hose clamps + a wood
block at the trash tier).

## Strap-carry vs small-cart base: real-world precedent

The brief wants this "light but rigid and wearable." Researched real
busker/barrel-organ carry rigs (sources added to
`docs/research/sources.md`, all public builder documentation, consistent
with that file's IP policy — none of this is from Lewis's paid plan set):

- **Dean Organ Builders' "Busker Organ"** page describes a hand-turned
  roll-playing busker organ carried on a **shoulder strap** specifically
  because it's "light and easy to operate" and needs to be genuinely
  portable for street work — direct confirmation that a strap-carry build
  is a real, established form factor for exactly this kind of instrument,
  not a novelty.
- **COAA journal #43, "A Wagon for 'Finster'" (Tim Wagner)** documents a
  commercial 20-note "bauchorgel" (belly organ) weighing only **12 pounds**
  with a **leather neck strap** and a side-mounted crank for mobility, and
  the author's own cart-frame build: 2x4 lumber frame, 1/4in plywood cap,
  screwed (not glued) fasteners "in case disassembly was needed" — the same
  mechanically-retained-over-glued principle this repo already uses for
  gaskets and the pressure-box lid.
- **Melvyn Wright's "Box cart" page (melright.com)** documents a combined
  storage/transport case-and-cart: external framing, a raised base panel,
  lawn-mower wheels on a 1/2in steel rod axle retained with washers and
  hitch-pin clips, and a removable dowel handle held by bolt-and-plywood
  hand-screws threaded into T-nuts — again, bolted/pinned for disassembly,
  not glued.

**Design choice for this stage**: both a chest-strap mount (webbing loops
or a repurposed belt, per `03-materials-matrix.md`'s "Straps (chest-worn)"
row) and a small-cart mount (an axle/wheel pair bolted to the base panel,
following the melright.com box-cart's retained-fastener pattern rather than
gluing) are supported options off the **same case**, sharing every other
panel — exactly how `docs/design/02-build-stages.md` stage 14 frames it
("A chest-worn build and a cart-mounted build share every other stage; only
this stage differs"). This doc doesn't add new generator code for straps/
cart mounting points yet (tracked below) — it records the researched
precedent and the design choice so stage 14's actual generator work starts
from real references rather than a guess.

## Test/jig for this stage

Per `docs/design/02-build-stages.md` stage 13's own test: **"dry-fit every
other completed stage into the case before any permanent fastening."**
`tools/case_layout/layout.py` provides two checks that implement this
directly, both covered by `tests/test_layout.py`:

1. **`verify_square(diagonal_a_mm, diagonal_b_mm, tolerance_mm)`** — the
   standard carpentry square-check: a rectangle is square iff its two
   corner-to-corner diagonals are equal. Measure both diagonals of the
   assembled base/front frame during dry-fit, before any glue or screws are
   final; equal within tolerance (default 2mm) means square. This is
   general, decades-old carpentry practice, not invented here.
2. **`verify_pipe_bay_fits_all(pipes, bay)`** — walks every pipe in the
   actual `pipes.json` and confirms it's assigned to a bay region and fits
   that region's depth/height with the same clearances the layout was
   built from. Returns a list of specific failures (which pipe, which
   dimension, by how much) rather than a bare pass/fail, so a builder knows
   exactly what to fix before gluing permanently. This catches the exact
   failure class the brief is worried about: a config edit (more notes, a
   wider scale) that grows a pipe *after* the case was already built to the
   old numbers.

**Physical procedure** (what the functions above are a stand-in/check for
when you don't yet trust the numbers on paper alone): dry-assemble the case
with clamps only (no glue, no screws), measure both base diagonals, then
set every real pipe (or a same-sized scrap blank, for notes not built yet)
into its rack position and confirm none touch their neighbors or the case
walls, and that the lid closes over the pressure-box bay without binding.
Only then commit to glue/screws.

## What's deferred (not forgotten)

- **Viewer wiring** (`viewer/app.js` rendering the case panels in 3D) is a
  deliberately deferred follow-up for this task, not an oversight — a
  sibling agent may be editing `viewer/app.js` concurrently this session,
  so this task's scope stayed in `tools/`, `docs/`, and `generated/` per
  the task brief. `viewer/index.html`'s stage-visibility panel already has
  a "case/panels" TODO row for exactly this.
- **Real pressure-box dimensions** replacing the current placeholder, once
  that generator exists (`docs/progress.md`).
- **Strap/cart-mount generator code** (stage 14 itself) — this doc
  researched and recorded the precedent and design choice (strap + cart as
  sibling options off the same case) but didn't yet add mounting-point
  geometry to `layout.py`; that's the next stage's actual build, tracked in
  `docs/progress.md`.
- **Crank-side clearance** integration — stage 13's brief also mentions
  "crank-side clearance," which depends on the crankshaft geometry stage
  (stage 8, not yet built). The case width/depth computed here doesn't yet
  reserve a crank-swing allowance; that's a follow-on once stage 8 exists.
