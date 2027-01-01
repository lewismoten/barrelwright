# Research: wind system — bellows, reservoir, pressure box

## Pressure target

Small crank/busker organs speak happily at low pressure — far lower than a
church organ's typical 50–100mm water column (≈ 490–980 Pa). Hobby crank-organ
plans and our cuckoo-clock comparison point (two tiny bellows, a hand's width
each, reliably sounding tuned whistles) both confirm **20–40mm water column
(≈ 195–390 Pa) is enough** for a compact flue pipe at our scale, provided the
cut-up and voicing are tuned for low pressure (see
`02-pipe-acoustics-and-scaling.md`). We default the design target to **30mm
w.c. (≈ 294 Pa)** and make it a config value (`wind_pressure_mm_wc`) so a
builder chasing more bass headroom can raise it, trading easier cranking for
louder low notes.

## Two-stage wind: feeder(s) + reservoir

Every source agrees on the same two-part pattern, which we keep:

1. **Feeder bellows** (crank-driven, usually a pair alternating so one is
   always delivering) pump air in pulses into —
2. **A reservoir** whose hinged/weighted or sprung top smooths those pulses
   into continuous, steady wind and sets the actual playing pressure.

This is *why* the project has separate "bellows" and "reservoir" stages rather
than one "bellows" stage — they do different jobs and should be tested
separately (see `jigs/test-pressure-rig.md`).

## Setting pressure: weighted vs. sprung top

- **Weighted top** (a load on the reservoir lid): pressure stays essentially
  constant across the whole range of travel — `W ≈ 5.2 × A × P` (W = pounds,
  A = top area in ft², P = inches w.c.), the standard static estimate from
  pipe-organ wind-system references. Simple, very linear, but the added mass
  resists quick pressure changes (more inertia) and is heavier for a
  chest-strapped instrument.
- **Sprung top**: lighter, reacts faster, but a simple expansion spring only
  holds the *intended* pressure at one specific amount of lid travel — pressure
  drifts as the reservoir empties and refills unless the spring geometry
  (e.g. a pantograph linkage) is designed to compensate.
- **Our default: sprung, with a counterweight-trim option.** A busker organ is
  worn or pushed, so we prioritize light weight; the sprung reservoir doc
  (`docs/design/02-build-stages.md`, reservoir stage) includes an adjustable
  trim weight you can add at the lid pivot specifically to flatten the
  pressure-vs-travel curve without going to a full counterweight system.
- **Relief/over-pressure valve.** Both the general pipe-organ wind references
  and a documented hobby bellows build (Quadrivium EnsembleBot's PipeWind)
  independently converge on the same safety feature: a simple spring-loaded
  valve in the reservoir lid, tripped by a string tied to the lid itself, that
  vents extra pressure once the lid reaches its working height. We include
  this as a required sub-part of the reservoir stage, not optional — it is
  what keeps an over-enthusiastic cranker from blowing a seam or overblowing
  every pipe sharp.

## Multi-pipe pressure stability (the "can it sound a chord" requirement)

The project's requirement that the bellows "maintain enough pressure to sound
multiple pipes at once, including deeper pipes" is a sizing problem, not a
mechanism problem:

- **Reservoir volume** must be large enough that opening several valves/holes
  at once (a chord) doesn't starve the pipes faster than the feeders can
  refill it. We size the reservoir in the design doc as a multiple of the
  single-largest-pipe's air consumption per second at target pressure, times
  the maximum simultaneous notes the config allows (default: all stopped bass
  pipes could in principle sound together, so we size for that worst case, not
  the average case).
- **Feed-hose diameter to each pipe** must not be the bottleneck. Narrow
  fish-tank airline tubing (a deliberately-supported cheap option per the
  brief) has noticeably more flow resistance than rigid pipe of the same bore;
  the materials matrix (`03-materials-matrix.md`) flags minimum bore per pipe
  rank so a bass pipe fed through soft aquarium tubing doesn't starve for
  wind while a treble pipe fed through rigid tube next to it speaks fine.
- **Resonance to avoid.** Pipe-organ acoustics references give a closed-form
  resonant frequency for a weighted reservoir, `f_res = 1882 / sqrt(h·p)` where
  `h` = reservoir height in mm and `p` = wind pressure in mm w.c. We use this
  only as a sanity check in the reservoir stage doc: at our low pressure
  target, reservoir height should stay clear of frequencies near any of the
  organ's own pipe fundamentals, or a struck chord can audibly "pump."

## Historical cross-check: concussion-bellows and weighted-vs-sprung reservoir

George Ashdown Audsley's *The Art of Organ-Building* (1905) — a genuinely
public-domain primary source, see `docs/research/09-historical-organ-
building-literature.md` §3 — adds two things worth recording here:

- **The concussion-bellows**: a small auxiliary bellows, pre-tensioned by
  springs to half-expansion, tapped directly into the wind-trunk between
  the reservoir and the pipes, specifically to damp *sudden transient*
  pressure sag/surge (exactly our "chord attack" scenario) faster than the
  main reservoir's own larger mass/travel can react. Documented, 19th-
  century, attributed to "Mr. Bishop, Organ Builder, of London." **This is
  a real candidate addition to `tools/wind_system/` — not built this
  session** (the source gives the mechanism and placement but no sizing
  formula for the auxiliary bellows' own spring rate/volume; Audsley
  himself says it needs case-by-case tuning, not a closed-form size) — see
  the cross-reference in `docs/design/09-wind-system-generator.md`.
- **Independent historical confirmation of the sprung-top choice below**:
  Audsley quotes F. E. Robertson's *Practical Treatise on Organ-Building*
  making the same "weights lag, springs respond instantaneously" argument
  this doc already makes from modern sources, with a period worked example
  (a reservoir supplying "the full organ for 10 seconds" at a 12-inch
  fall, where a struck chord's top-board has to descend faster than a
  weight alone can follow, so "the pressure falls" until the spring — not
  the inertia of a weight — catches up). This doesn't change our design
  choice (already sprung); it's corroborating evidence the choice matches
  a documented period engineering argument, not just modern hobbyist
  practice.

## Bellows construction

Weighted/sprung wedge bellows are a hinged-board-and-gusset design regardless
of scale (the same geometry scales from a cuckoo clock's hand-sized bellows up
to a church organ's). The gusset — the flexible, airtight folding side wall —
is the part every source treats as the make-or-break material choice:

- **Traditional**: leather, glued/tacked, oiled or waxed for airtightness.
  Durable, correct-feeling, requires leatherworking skill/tools and a source
  of leather.
- **Cheap/accessible substitute validated by multiple hobby sources**: heavy
  fabric (canvas, denim, rip-stop) coated or backed with a flexible airtight
  layer — rubberized cloth, vinyl, or (per the brief's own cardboard-and-tape
  option) **duct tape itself as the airtight layer over a cloth or paper
  hinge**, folded in a zig-zag gusset pattern. This is the default for the
  cardboard-tier build; see the bellows stage in `02-build-stages.md` for the
  fold pattern and a leak-test procedure using the pressure-test rig.
- **3D-printed/laser alternative**: rigid accordion-folded panels (laser-cut
  plywood or acrylic) hinged with cloth-tape strips at each fold, gasketed
  with closed-cell foam tape at the panel edges — trades some range of motion
  for a very easy air-tightness check (rigid panels don't develop pinholes the
  way flexed fabric can over time).
