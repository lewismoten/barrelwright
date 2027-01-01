# Wind-system generator: bellows, reservoir, pressure box

Implements the sizing math from `docs/research/03-wind-system-bellows-
reservoir.md` as a real, tested generator — `tools/wind_system/` — mirroring
`tools/pipe_scale`'s pattern (physics module → SVG export → CLI → tests).
Produces a `wind_sizing.json` sizing report plus three cuttable SVGs
(`bellows.svg`, `reservoir.svg`, `pressure_box.svg`) per material tier, from
the same organ config that drives `tools/pipe_scale`.

## The sizing problem, and how we solve it

The brief's requirement — "maintain enough pressure to sound multiple pipes
at once, including deeper pipes" — is fluid-dynamics sizing, not a mechanism
problem (see `docs/research/03-...md`). Two quantities drive everything
else:

1. **How much air does the worst-case chord actually draw?** (a flow-rate
   problem, in m³/s)
2. **How much air must the bellows move per stroke, and how much must the
   reservoir hold in reserve, to supply that draw without audible pressure
   sag between feeder strokes?** (a buffer-sizing problem, in m³)

### 1. Per-pipe flow rate — Bernoulli jet through the windway

Each pipe's flue (windway) opening is a small orifice the wind jet escapes
through to excite the mouth. The physics here is textbook Bernoulli flow
through an orifice under a pressure head, not an organ-specific formula:

```
jet velocity   v = sqrt(2 * ΔP / ρ)            (ΔP in Pa, ρ = air density)
flue area      A = mouth_width_mm * windway_gap_mm
flow rate      Q = v * A
```

`mouth_width_mm` and `windway_gap_mm` are **reused directly** from
`tools/pipe_scale/scale.py`'s `PipeSpec` (already computed per note from the
pipe's own scale and cut-up) rather than inventing a second bore model — a
change to the pipe scaling automatically flows through to wind sizing.
`ΔP` comes from the config's `wind.pressure_mm_wc` (converted to Pa via
`1mm w.c. = 9.80665 Pa`, the standard hydrostatic relationship: ρ_water · g ·
1mm). `ρ_air = 1.2 kg/m³` (20°C, sea level, standard value).

**Show the work, worked example** (20-note cardboard config, 30mm w.c.):
jet velocity at 30mm w.c. ≈ 22.1 m/s (`sqrt(2 × 294.2 Pa / 1.2 kg/m³)`). The
lowest pipe (A3, mouth 70mm, windway gap ~1.75mm) draws roughly 2.7 L/min;
the whole 20-pipe worst-case chord draws **777.5 L/min** (see
`generated/wind_system/20-note-cardboard/wind_sizing.json`).

This also gives two directly-testable physical relationships, which the
unit tests check explicitly:
- **Doubling the windway gap (the flue "bore") doubles the flow rate** —
  flue area is linear in gap width at fixed mouth width.
- **Doubling the mouth width doubles the flow rate** the same way.
- **A bass pipe draws more air than a treble pipe** at the same pressure,
  because both its mouth width and its windway gap are larger.

### 2. Worst-case chord selection

Per the research doc: "all stopped bass pipes could in principle sound
together, so we size for that worst case, not the average case" — and
explicitly **including the deepest/largest-bore pipes which draw the most
air**, not just any N pipes. `select_worst_case_chord()`:
- If `wind.max_simultaneous_notes` is `null` or ≥ the full pipe count, the
  worst case is simply every pipe (matches the research doc's own stated
  default).
- Otherwise it picks the **N pipes with the highest individual flow rate**
  (generally the lowest/widest pipes), not N arbitrary pipes — this is what
  "including the deepest/largest-bore pipes" means as a selection rule, not
  just a count.

### 3. Bellows displacement per stroke

Per the research doc: "Feeder bellows (crank-driven, usually a pair
alternating so one is always delivering)." One full crank revolution = one
full pump cycle. With `feeder_count` feeders evenly phase-offset across that
revolution, the system must deliver the worst-case chord's total flow **on
average** across one revolution; split evenly across `feeder_count` strokes:

```
stroke_period_s = 60 / crank_rpm
displacement_per_stroke = (total_chord_flow_m3_s * stroke_period_s / feeder_count) * margin
```

`margin = 1.15` (15% over the bare physics) — an explicit, labeled
engineering margin for real pumping inefficiency (leakage, valve lag,
incomplete stroke fill), not a measured constant. `crank_rpm` (default 60,
"~1 rev/sec") and `feeder_count` (default 2, per the research doc's
documented pair) are both exposed parameters, not hardcoded.

**Worked example**: 20-note cardboard config, default crank speed and
feeder count → **7.45 L displacement per stroke**, laid out as a
352×352mm top/bottom board pair at the trash tier.

### 4. Reservoir buffer volume

The reservoir must bridge the longest gap between successive feeder
deliveries without the lid bottoming out (the audible "pressure sag" the
brief calls out). With `feeder_count` feeders evenly phase-offset, the
longest any single feeder's delivery gap can be is:

```
gap_seconds = (60 / crank_rpm) / feeder_count
buffer_volume = total_chord_flow_m3_s * gap_seconds * margin
```

`margin = 1.3` (30% over the bare buffer-time requirement) — again an
explicit safety margin, not a measured figure, in the same spirit as
`pipe_scale`'s `voicing_margin`.

**Worked example**: same config → **8.42 L buffer volume**, laid out as a
280×200×150mm box at the trash tier (150mm assumed working/lid-travel
height).

This directly gives the two "more load needs more buffer" sanity checks the
task asked for, both unit-tested:
- **More simultaneous pipes → bigger reservoir.** Sounding 5 identical pipes
  at once needs exactly 5× the buffer volume of sounding 1 (flow is
  additive; buffer volume is linear in flow).
- **Faster cranking → smaller reservoir, more bellows throughput per
  stroke.** A faster crank refills the reservoir more often (smaller gap,
  smaller buffer needed) but each individual stroke still has to move the
  same *average* air over a shorter window... actually the reverse for
  displacement: a **slower** crank needs a **bigger** displacement per
  stroke (same average flow, spread over a longer revolution period) — this
  exact relationship is asserted in
  `test_faster_crank_needs_less_reservoir_buffer_but_more_bellows_throughput`.

### 5. Resonance and weighted-top sanity checks

Two more formulas straight from the research doc, included as non-blocking
warnings/derived values rather than hard constraints:

- **Reservoir resonance**: `f_res = 1882 / sqrt(h_mm * p_mm_wc)` (Craftsman
  Pipe Organs / A.J. Taylor, Institute of Acoustics). `compute_wind_sizing`
  computes this at the assumed working height and **warns** if it lands
  within 3% of any of the organ's own pipe fundamentals (a struck chord
  could audibly "pump" at that coincidence).
- **Weighted-top load**: `W ≈ 5.2 × A(ft²) × P(in. w.c.)`, reworked to plain
  SI (`W = pressure_pa × area_m2`, converted to kg via standard gravity) so
  the reservoir SVG can print a real trim-weight figure even though the
  project's default reservoir top is sprung, not weighted (per the research
  doc) — useful for a builder who wants the simpler, very-linear weighted
  variant, or just a trim weight on the sprung design.

## Material tiers

Mirrors `docs/design/03-materials-matrix.md`'s existing bellows/reservoir/
pressure-box rows, now actually parameterizing the generator:

| Part | Trash/thrift tier | Hardware tier | Makerspace tier |
|---|---|---|---|
| Bellows rigid panels | Layered/laminated corrugated board (1.2mm nominal) | 1/4" (6mm) plywood | Laser-cut plywood/acrylic (4mm), 0.15mm kerf compensated |
| Bellows gusset (flex wall) | Cloth hinge (old cotton shirt/pillowcase) + duct-tape airtight layer, zig-zag folded | Rip-stop nylon + fabric-backed vinyl, or rubberized cloth | Same flexible fabric approach, **or** a flexible rubber/silicone bladder as the accordion-fold alternative (no upgrade needed for the fabric gusset itself — see materials matrix) |
| Reservoir box | Corrugated board, laminated, weighted-board top (belt buckle/washers) | Plywood panels, screen-door/garage-sale springs | Laser-cut plywood/acrylic, 3D-printed calibrated weight shell for trim |
| Pressure box | Laminated corrugated board, taped seams | 1/2" plywood, wood glue | Laser-cut finger-jointed plywood, or clear acrylic (see `05-program-readers-and-roll-options.md`) |

`tools/wind_system/svg_export.py`'s `MATERIAL_THICKNESS_MM` and
`MATERIAL_KERF_MM` dicts encode the per-tier thickness/kerf numbers used for
layout; `--bellows-material` / `--reservoir-material` / `--pressure-box-
material` on the CLI select per-part tier independently, same "material
choice per part, not per instrument" philosophy as the rest of the repo
(`docs/design/00-overview-and-goals.md` goal 3).

## What the generator actually produces

`python3 tools/wind_system/cli.py <config.json> --out <dir>` writes:

- **`wind_sizing.json`** — the full "show your work" sizing report: per-pipe
  flow table for the chosen worst-case chord, total flow, bellows
  displacement, reservoir buffer volume, resonance check, any warnings.
- **`bellows.svg`** — top board + bottom board (rigid rectangles, sized from
  the required displacement ÷ an assumed stroke height) + the gusset
  unrolled flat as a trapezoid with zig-zag fold lines, plus an inlet/outlet
  flap-valve marker on the bottom board. **Explicitly labeled
  approximation**: a hinged wedge bellows sweeps a tapering volume (the
  hinge end barely moves), not a clean prism, so `board_area × stroke_height`
  is a deliberate slight over-estimate — erring toward more air than the
  physics demands rather than under-building. The gusset's unrolled flat
  shape is likewise an approximation of the true stepped zig-zag.
- **`reservoir.svg`** — bottom, front, back, left, right panels (fixed
  working height) + a separate hinged lid panel with the lid's **required**
  spring-loaded relief/spill valve marked (per the research doc: "required
  sub-part of the reservoir stage, not optional") and a printed trim-weight
  figure.
- **`pressure_box.svg`** — bottom/front/back/left/right/top panels, sized
  from the **actual pipe count and footprint** (not a fixed assumed size —
  directly answering the "bass pipes don't fit" failure mode in
  `docs/research/05-known-failure-modes-and-lessons.md` item 6). The top
  panel gets one feed hole per pipe, bored to that pipe's own computed
  `foot_bore_mm` and positioned by its own `width_mm`, each labeled with its
  note name. The front panel gets an inspection-window cutout.

All three SVGs follow the same drawing convention as
`tools/pipe_scale/svg_export.py`: millimeter units (`viewBox` 1:1 to mm), red
outline = cut line, blue/green dashed = fold/reference line, labeled
dimensions printed directly on the part.

Run against all 3 example configs, output committed under
`generated/wind_system/<config-name>/` (20-note-cardboard/trash,
20-note-laser-plywood/makerspace, 26-note-midi/trash — tier chosen to match
each config's general material intent). Spot-checked in a real browser
(rendered SVG, confirmed panel count/labels/valve markers/feed holes
visually match the generated geometry, not just the text content).

## Test/jig procedure — the real integration test of the pressure-test rig

This is where `jigs/test-pressure-rig.md` stops being a standalone tool and
becomes the actual acceptance test for the assembled bellows + reservoir.
Per `docs/design/02-build-stages.md` stages 3–4 and the staged-isolation
testing principle (`docs/research/05-...md`): test bellows alone, then
reservoir fed from the (already-tested) bellows, each against the rig's
water-column manometer.

1. **Build the water-column gauge first** (`jigs/test-pressure-rig.md`,
   "Required: a water-column pressure gauge") — a U-tube of fish-tank
   airline, half-filled with water, T-fitted into the air path. The height
   difference in mm **is** the pressure in mm w.c., the exact unit this
   whole sizing doc uses. Build this before testing anything wind-carrying.

2. **Feeder (bellows) isolation test** — block the bellows outlet, work it
   by hand. Confirm it holds air (no audible hiss via the ear-tube method)
   before connecting anything else. The rig itself isn't even needed here;
   the bellows is its own pressure source for this one test
   (`jigs/test-pressure-rig.md`'s per-stage table).

3. **Reservoir hold-time test** — connect the reservoir's inlet to the
   **hardware tier or bucket-gasometer tier** of the test rig (the trash
   tier's hand-bulb/balloon isn't steady enough to trust a hold-time or sag
   reading, per the rig doc), with real feeders disconnected. Pressurize to
   the config's `wind.pressure_mm_wc` target and confirm the reservoir rises
   and **holds** at that reading on the manometer for a reasonable number of
   seconds with no input (a sprung or weighted top should not visibly creep
   down while sitting still — if it does, that is a leak, not a sizing
   problem, and should be ear-tube-checked before touching the sizing
   numbers). Confirm the relief valve trips before the lid over-travels.

4. **The actual integration test — multi-note chord sag**: with the
   reservoir now verified leak-tight on its own, feed it from the real
   bellows (or the bucket-gasometer tier if the bellows aren't built yet)
   and open the number of pipe-feed holes this doc's `wind_sizing.json`
   used for the worst-case chord (or as many real pipes as exist so far).
   Watch the manometer while all of them sound together:
   - **Pass**: the water-column reading stays within a few mm of the
     target `pressure_mm_wc` (a small dip during the initial draw is
     expected; it should recover within a stroke or two, not continue
     sagging).
   - **Fail**: if the reading keeps dropping and doesn't recover, the
     built reservoir is smaller than `wind_sizing.json`'s
     `reservoir.buffer_volume_liters`, or the feed hoses are bottlenecking
     flow before it ever reaches the reservoir (check hose bore against
     `03-materials-matrix.md`'s per-pipe minimum bore notes first — a
     correctly-sized reservoir can still "fail" this test if a narrow hose
     is the real bottleneck).
   - This is exactly the failure mode a 2024 Busker Organ Forum build log
     reported directly ("insufficient air for simultaneous pipes," cited in
     `docs/research/05-...md`) — this test exists specifically to catch that
     *before* final assembly, not after.

5. **Resonance spot-check**: while chord-testing, listen for an audible
   "pumping"/wobble in the wind supply in time with playing, not just a
   static sag. If present, check the played chord's frequencies against
   this doc's `resonance_hz_at_working_height` warning — the fix is
   changing the reservoir's working height (its available lid travel), not
   the bellows.

Every number in step 4's pass/fail check comes directly from this
generator's `wind_sizing.json` for the same config — the sizing math isn't
just documentation, it's the acceptance criterion the physical build is
checked against.

## Known limitations / explicitly flagged approximations

- **Bellows board-area-from-volume is a deliberate over-estimate** (see
  above) — a true wedge bellows sweeps less than a flat prism at the same
  board footprint and stroke height, since the hinge edge doesn't travel.
  Treat the generated board size as a safe starting point, not an exact
  minimum.
- **Flue-area flow model treats the windway as a simple rectangular
  orifice** — real flue-pipe voicing has secondary loss effects (boundary-
  layer friction in a very thin slit, jet contraction) that a bare Bernoulli
  orifice model doesn't capture. The explicit safety margins (15% bellows,
  30% reservoir) are sized to absorb this kind of real-world discrepancy,
  not to match a CFD-grade pipe-flow model — this is an engineering sizing
  tool, not a research-grade acoustic flow simulation.
- **`crank_rpm`, `feeder_count`, bellows stroke height, and reservoir
  working height are all labeled assumptions**, not measured or sourced
  constants — every one is a CLI/function parameter so a real build's
  measured numbers (actual comfortable cranking speed, actual bellows
  throw) can be plugged back in to re-run the sizing, which is the intended
  workflow once a prototype bellows exists.
- **No physical prototype built yet** — this doc's worked examples and the
  committed `generated/wind_system/` output are run against the existing
  example configs' computed pipe geometry, not yet checked against a real
  built bellows/reservoir (tracked in `docs/progress.md`; the test/jig
  procedure above is exactly the step that would close that gap).
- **Concussion-bellows not modeled.** A documented period technique
  (George Ashdown Audsley, *The Art of Organ-Building*, 1905 — see
  `docs/research/09-historical-organ-building-literature.md` §3a and
  `docs/research/03-wind-system-bellows-reservoir.md`'s new cross-check
  section) is a small auxiliary spring-loaded bellows tapped into the
  wind-trunk close to the pipes, reacting faster than the main reservoir to
  a sudden chord-attack transient. This generator only sizes/draws the
  feeder + main reservoir + pressure box; a concussion-bellows is a real,
  sourced upgrade path for a build that still "pumps" audibly on a fast
  chord even after the reservoir-buffer sizing above checks out — not
  implemented because the source gives no closed-form sizing rule for it
  (period builders tuned it empirically per instrument), so there's nothing
  to port into `sizing.py` yet, only the mechanism and its placement.
