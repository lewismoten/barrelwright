# Drivetrain generator: crank, flywheel, gearing, clutch, connecting rods

This is the mechanism between "a hand turning a crank" and (a) the bellows
reciprocating and (b) the barrel/roll advancing at a musically useful,
steady rate. Covers the build stage list in `00-overview-and-goals.md`:
cranking wheel, pulleys and drive discs, handles, crankshaft, hose
connections to the wind system, clutch mechanism, connecting rods.
Generator code: `tools/drivetrain/`.

## Mechanism choice and why

Per `docs/research/06-crank-drivetrain-and-speed-regulation.md`, the
default mechanism is **a flywheel on the crankshaft, feeding a fixed-ratio
gear/pulley reduction to the barrel/roll** — the documented mechanism on
real hand-cranked barrel and street organs (Wikipedia's barrel-organ
article: "a worm gear on the crank shaft causes the barrel to rotate
slowly"; a COAA journal article on Dutch street organs: "pumped by a hand
crank on a large fly-wheel"). This needs no electronics and directly
addresses the physics of the problem: a bare shaft has no energy reservoir
to draw on between uneven crank strokes; a flywheel does, and a fixed
reduction (worm gear, self-locking against overrun) keeps the barrel from
running ahead or lagging independent of the crank.

The same wind-path design already in
`docs/research/03-wind-system-bellows-reservoir.md` (reservoir/regulator
smooths bellows-stroke pressure pulses into steady wind) still applies
downstream of the crankshaft's bellows offset — this doc only covers the
mechanical side (crank → flywheel → gearing → barrel, and crank →
crankshaft offset → bellows), not the pneumatic side again.

**Documented but not built: a true centrifugal/flyball governor** (US
Patent 648,193, 1900, "Speed-Governor... especially adapted for... street-
pianos and barrel-organs"). A governor sheds excess energy via friction
rather than storing/releasing it via flywheel mass, so it gets tight speed
regulation *without* the mass penalty the sizing math below shows a
flywheel needs — the honest trade-off is more moving parts (pivoted
flyweights, a brake band, a return spring) for a benefit (speed held near a
set point regardless of average cranking rate, not just smoothed) the base
kit's goals don't require. Flagged here as the real upgrade path for a
builder who wants tighter tempo control than flywheel+gearing delivers,
consistent with `00-overview-and-goals.md`'s practice of recording real
future stages rather than inventing a worse in-between mechanism.

## The sizing math (`tools/drivetrain/sizing.py`)

All formulas are standard mechanical-engineering relations (not organ-
specific), sourced in `docs/research/06-...md`:

1. **Pitch-wobble tolerance → coefficient of speed fluctuation.** A
   builder picks a musically-meaningful tolerance in cents
   (`target_cents_wobble`); `speed_coefficient_from_cents` converts that to
   `Cs = (ω_max − ω_min)/ω_mean` via `Cs = 2·(2^(cents/1200) − 1)`
   (inverse of `cents = 1200·log2(1 + Cs/2)`).
2. **Required flywheel inertia.** `I = ΔE / (ω_mean² · Cs)`, where `ΔE` is
   estimated as a fraction of mean hand-crank torque's energy over one
   revolution (`torque_fluctuation_fraction · hand_torque_nm · 2π`) — an
   explicitly labeled engineering estimate of human cranking unevenness,
   not a measured constant; tune it against a real build's actual torque
   trace if one is ever captured.
3. **Flywheel mass.** Solid disc: `m = 2I/r²`. Rim/hoop (mass concentrated
   at the rim — the trash-tier "weighted bicycle-wheel-rim-style disc"):
   `m = I/r²`, i.e. **half** the disc mass for the same inertia at the same
   radius, which is why every tier's disc design pushes mass to the rim
   (see the SVG section below) rather than leaving a uniform disc.
4. **Crankshaft diameter.** Standard torsion-shaft sizing:
   `d = (16·T·SF / (π·τ_allow))^(1/3)`, `T` the estimated hand-crank
   torque, `τ_allow` the shaft material's allowable shear stress, `SF` a
   safety factor — run separately per material tier (a hardware-store steel
   rod's allowable shear is far higher than a scavenged wood dowel's, so
   the same formula legitimately gives a much larger trash-tier diameter).
5. **Gear/pulley ratio and worm-wheel tooth count.** `ratio =
   crank_rpm_mean / barrel_target_rpm`; a worm wheel realizing that ratio
   with `worm_starts` thread starts needs `teeth = round(ratio ·
   worm_starts)`.
6. **Clutch.** A simple friction-disc clutch's torque capacity is `T =
   n·μ·N·r_mean` (n = friction surfaces); sized here for the *barrel-side*
   torque (post-reduction, i.e. `hand_torque / gear_ratio`), since the
   clutch's job is disengaging the barrel from the drivetrain (to reset/
   rewind it) without needing to hold the full crank-side torque.

### Why the default numbers come out heavier than you might expect

Running the defaults (`python3 tools/drivetrain/cli.py --out
generated/drivetrain`) at a 60 rpm mean crank speed gives a required
flywheel inertia around 0.68 kg·m² and, at an 18cm rim radius, a rim-style
flywheel mass around **21 kg** — heavier than a hand-held busker organ
would want. This isn't a bug in the formula; it's the genuine physical
consequence of `I = ΔE/(ω²·Cs)`: at a slow, low-power hand-crank speed,
`ω²` is small, so even a small `Cs` (tight tolerance) or a small `ΔE`
forces a comparatively large required inertia, and a small-radius disc then
needs a lot of mass to supply that inertia (`m = I/r²`). The defaults here
deliberately use a **loose** tolerance (`target_cents_wobble=60`, landing
in the "moderate variation acceptable" `Cs` range from the flywheel-design
literature, not precision-machine territory) — this matches the documented
real-world reality (`06-...md`'s Maikstrings citation: operators are taught
to crank evenly *because* the mechanism doesn't eliminate wobble, only
damps it) rather than pretending a light, hand-cranked instrument can hit
engine-grade speed uniformity for free. **The honest options a builder has,
surfaced directly by this tool, are:**
- Accept more wobble (raise `target_cents_wobble`) to keep the flywheel
  light/small — appropriate for a chest-worn or light cart build.
- Accept a bigger and/or heavier flywheel (raise `flywheel_radius_m`,
  which reduces required mass by `r²`, or just accept more mass) for a
  stand/cart-mounted build — this is the documented Dutch-street-organ
  large-flywheel precedent.
- Add the centrifugal governor (documented, not yet built) for tight
  tolerance without the mass penalty.
None of these is "wrong" — which one to pick is a real build trade-off this
generator exposes in numbers, not a default it silently hides.

## Material tiers (`tools/drivetrain/svg_export.py`)

Mirrors `03-materials-matrix.md`'s existing rows for pulleys/drive discs and
crank handle:

| Part | Trash tier | Hardware tier | Makerspace tier |
|---|---|---|---|
| Drive disc / flywheel | Scavenged CD/record-LP/coffee-can-lid blank with a drawn rim-weighting guide ring (glue washers/weights around the ring to concentrate mass at the rim, matching the rim/hoop inertia math) | Hardware-store pulley stock with a drawn V-groove reference | Laser-cut plywood disc with a 5-spoke relief pattern cutting material from the middle (achieves the same rim-weighted inertia strategy by removing center mass instead of adding rim mass) |
| Crank handle | Wooden spoon handle/dowel, drilled for a free-spinning grip | Cabinet knob on a threaded rod | 3D-printed ergonomic handle, free-spinning on a press-fit bearing |

Every generated disc also carries a single radial **"RPM mark"** at one rim
point on every tier — the one mark the build-stage test below needs, so no
part needs a later modification to add it.

Generate all three tiers' cut files plus the sizing report:
```
python3 tools/drivetrain/cli.py --out generated/drivetrain
```
writes `generated/drivetrain/drivetrain.json` (full config + computed spec)
and `generated/drivetrain/svg/{drive_disc,crank_handle}_{trash,hardware,makerspace}.svg`.

## Build-stage test/jig: verify steady rate before connecting pipes

Per the staged-isolation testing philosophy already established in
`05-known-failure-modes-and-lessons.md` (test feeders, then reservoir, then
pressure box, then pipes, each independently before the next is connected),
the crank/drivetrain assembly should be verified **on its own, with no wind
system or pipes attached at all**: crank it, and confirm the barrel/roll
output shaft holds a steady rate within the chosen tolerance.

**The test: a stroboscope/marked-disc RPM check**, using the single RPM
mark already on the generated drive disc (no extra part needed) —
documented, low-cost technique, not invented for this project
(`docs/research/06-...md`):
1. Crank at a comfortable, deliberately *uneven* pace for several seconds
   (the point is to stress-test the flywheel/gearing's smoothing, not to
   crank perfectly).
2. **Zero-cost method**: film the marked disc with a phone in slow-motion
   mode (most phones: 120–240 fps) for a fixed time window (e.g. 10
   seconds) and count how many times the mark passes a fixed reference
   point; `rpm = passes / (seconds/60)`. Repeat at the barrel-side output
   shaft (after the gear reduction) and compare against
   `cfg.barrel_target_rpm` — the gear ratio predicts how many barrel-shaft
   marks should pass per crank-shaft mark pass.
2. **App-assisted method**: any of the free stroboscope-style phone apps
   cited in `06-...md` (camera-frame-rate or flash-strobe mode) — dial the
   strobe/frame rate until the mark appears to freeze in place; the dialed
   rate is the RPM, read directly with no manual counting.
3. **Pass/fail**: record RPM at the barrel-side shaft across at least 3
   deliberately-uneven cranking runs. The run-to-run and within-run RPM
   spread, converted to `cents_from_speed_coefficient(Cs_measured)`, should
   stay under the value this generator computed for the chosen
   `target_cents_wobble` — if it doesn't, the flywheel/gearing choice needs
   revisiting (bigger flywheel, different ratio, or accept the governor
   upgrade) **before** any pipes are built against it, so a tempo problem
   is caught at this cheap, wind-free stage rather than after the whole
   instrument is assembled.

This test needs nothing but a phone and (optionally) a free app — the same
"don't over-invest in tooling before validating the mechanism" principle
already used for the bucket-gasometer pressure rig in
`jigs/test-pressure-rig.md`.

## What's verified this session vs. still open

- **Verified**: `tools/drivetrain/tests/test_sizing.py` — 31/31 checks
  passing, covering every formula's known relationships (rim flywheel needs
  half a solid disc's mass for the same inertia; tighter `Cs` and higher
  `ΔE` both raise required inertia; higher mean speed lowers it; crankshaft
  diameter scales with `allow_shear^(-1/3)`; clutch capacity matches
  target torque × safety factor; worm-wheel teeth scale with ratio and
  starts; `cents_from_speed_coefficient`/`speed_coefficient_from_cents`
  round-trip and hit the exact one-octave case). `tools/drivetrain/cli.py`
  run against the default config, producing a real `drivetrain.json` and
  6 SVGs (3 tiers × 2 parts), committed under `generated/drivetrain/`.
- **Not built/verified**: the centrifugal governor itself (documented as a
  real upgrade path, no part designed); connecting-rod and hose-connection
  *generators* specifically (the materials-matrix rows already existed and
  are unchanged; this session's code covers disc/handle sizing and cut
  files, not a connecting-rod-length or hose-barb generator — that would
  need the bellows-stroke geometry from the wind-system stage as an input,
  not yet wired up); no physical prototype has been built or measured
  against these numbers — the stroboscope jig above is how that
  verification should happen once a real crankshaft/flywheel/gearing
  exists, not yet run against real hardware.
