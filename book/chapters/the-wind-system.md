# The Wind System

A pipe only speaks cleanly if the air reaching it is steady, and steady
enough to stay steady even when several pipes draw on it at once. This
chapter covers the real fluid-dynamics sizing behind `tools/wind_system`
— the bellows, reservoir, and pressure box generator — built and tested
against all three of the project's example configurations, not a
hand-waved estimate.

## Pressure target: lower than you might expect

A church organ typically runs 50–100mm water column (roughly 490–980
pascals). Small crank/busker organs speak happily at far less — hobby
crank-organ practice and the cuckoo-clock comparison in *History and
Precedents* both point to **20–40mm water column (≈195–390 Pa)** being
enough for a compact flue pipe at this scale, provided the cut-up and
voicing are tuned for low pressure. This project's default target is
**30mm w.c. (≈294 Pa)**, exposed as a configuration value so a builder
chasing more bass headroom can raise it, trading easier cranking for
louder low notes.

## Two-stage wind, and why it's two stages

Every source agrees on the same pattern: a **feeder bellows**, crank-
driven (usually a pair, alternating so one is always delivering), pumps
air in pulses into a **reservoir**, whose hinged, weighted or sprung top
smooths those pulses into continuous, steady wind and actually sets the
playing pressure. This is why the project treats "bellows" and
"reservoir" as separate build stages with separate tests rather than one
"bellows" stage — they do genuinely different jobs, and testing them
together makes a leak in one indistinguishable from an undersizing
problem in the other.

## Setting pressure: weighted versus sprung

- **Weighted top** (a load on the reservoir lid) holds pressure nearly
  constant across the whole range of lid travel, following the standard
  static estimate `W ≈ 5.2 × A × P` (pounds, square feet, inches w.c.).
  Simple and very linear, but the added mass resists quick pressure
  changes and is heavier for a chest-strapped instrument.
- **Sprung top** is lighter and reacts faster, but a simple spring only
  holds the intended pressure at one specific amount of lid travel —
  pressure drifts as the reservoir empties and refills unless the spring
  geometry compensates.
- **This project's default is sprung, with a counterweight-trim option**,
  prioritizing the light weight a worn or pushed instrument needs. This
  choice has genuine period corroboration: Audsley's 1905 treatise quotes
  an earlier authority, F. E. Robertson, making the identical "weights
  lag, springs respond instantaneously" argument with a worked example —
  a struck chord needs the top-board to descend faster than a weight
  alone can follow, so pressure briefly sags under a weighted top in
  exactly the scenario this project's own reservoir sizing is built to
  survive. Independent confirmation of an already-made choice, not a new
  one.
- **A required relief/over-pressure valve**: a simple spring-loaded valve
  in the reservoir lid, tripped by a string tied to the lid itself, vents
  extra pressure once the lid reaches its working height. This exact
  mechanism — down to the string — is independently documented in both
  a modern hobby bellows build log and Hinton's 1881 *Practical
  Organ-Building*, which describes a spring-loaded safety valve "held
  closed by any simple application of a stout spring," opened by a string
  tied beneath it. It is required, not optional, because it's what keeps
  an over-enthusiastic cranker from blowing a seam or overblowing every
  pipe sharp.

![A hinged bellows feeding a weighted reservoir with a relief valve](../images/fig-bellows-reservoir.png)

## The sizing problem, worked through the real generator

"Maintain enough pressure to sound multiple pipes at once, including
deeper pipes" is a sizing problem, not a mechanism problem. `tools/
wind_system/sizing.py` solves it from two real quantities:

**Per-pipe flow rate**, from textbook Bernoulli flow through the flue's
orifice:

```
jet velocity   v = sqrt(2 * ΔP / ρ)
flue area      A = mouth_width_mm * windway_gap_mm
flow rate      Q = v * A
```

`mouth_width_mm` and `windway_gap_mm` are reused directly from the pipe
generator's own computed values — a change to the pipe scaling flows
through automatically, rather than needing a second bore model kept in
sync by hand. At 30mm w.c., jet velocity works out to roughly 22.1 m/s;
for the 20-note cardboard example configuration, the single lowest pipe
draws about 2.7 L/min, and the worst-case chord — all 20 pipes sounding
together — draws **777.5 L/min**.

**Worst-case chord selection** picks the highest-flow pipes (generally
the widest/lowest ones), not an arbitrary count, since the project's own
design principle is to size for all stopped bass pipes sounding at once
rather than an average case.

**Bellows displacement per stroke** and **reservoir buffer volume** both
derive from a feeder-phase/revolution-period model — one full crank
revolution is one full pump cycle, split evenly across however many
feeders the configuration specifies, with an explicit safety margin
(15% for bellows displacement, 30% for reservoir buffer) covering real
pumping inefficiency rather than trusting the bare physics exactly. For
the same 20-note example: **7.45 liters of displacement per stroke**, and
**8.42 liters of reservoir buffer volume**. Both `crank_rpm` and
`feeder_count` are exposed configuration values, not hardcoded constants.

Two directly testable relationships fall straight out of this model, and
are checked by the project's own unit tests: doubling the windway gap or
the mouth width exactly doubles per-pipe flow; and five identical
simultaneous pipes need exactly five times the reservoir buffer of one.

## Historical corroboration: the Hydraulis

Hero of Alexandria's *Pneumatics* describes an ancient water organ, the
Hydraulis: a hand pump forces air under an inverted vessel standing in
water, and the displaced water's own weight presses steadily on the
trapped air, smoothing the pump's pulses into steady wind — exactly the
reservoir's job, just using water pressure instead of a weighted lid.
This genuinely ancient, well-documented mechanism is the real basis for
the bucket-gasometer constant-pressure test rig described in *Tuning and
Verification*, not a novelty invented for this project.

## Bellows construction: the gusset is the make-or-break part

A weighted or sprung wedge bellows is the same fundamental shape at any
scale — the flexible, airtight folding gusset wall is the part every
source treats as the real material decision. Traditional leather,
glued and oiled or waxed, is durable and correct-feeling but its own
skill and sourcing problem. The accessible substitute, validated by
multiple hobby sources, is heavy cloth (canvas, denim, ripstop) backed
with a flexible airtight layer — rubberized cloth, vinyl, or this
project's own cloth-plus-duct-tape layering, folded in a zig-zag gusset
pattern. A rigid accordion-folded laser-cut or 3D-printed alternative
trades some range of motion for panels that don't develop pinholes the
way repeatedly flexed fabric can.

## A real, recorded design limitation: the concussion-bellows

A sudden chord attack — several pipes opening at once — is exactly the
transient this project's reservoir buffer sizing is built to survive on
average, but Audsley's 1905 treatise describes a specific, named fix for
*fast* transients that the main reservoir's larger mass and travel can't
react to quickly: a **concussion-bellows**, a small auxiliary bellows
pre-tensioned by springs to half-expansion, tapped directly into the
wind-trunk between the reservoir and the pipes. On a sudden demand spike
it presses its own small reserve into the trunk faster than the main
reservoir's mass can respond; on a sudden drop it absorbs the surplus the
same way. This is a genuine candidate addition to the wind-system
generator, **not built**, because the source gives the mechanism and its
placement but no sizing formula for the auxiliary bellows' own spring
rate or volume — period builders tuned it empirically per instrument, and
there is nothing closed-form to implement yet. A build that still "pumps"
audibly on a fast chord, even after passing this chapter's reservoir
sizing, is the signal to research and add this part.

## Known limitations, stated plainly

- **Bellows board area is a deliberate over-estimate.** A real hinged
  wedge bellows sweeps less volume than a flat prism at the same board
  footprint and stroke height, since the hinge edge barely moves. The
  generator errs toward more air than the physics demands, not less.
- **The flue-area flow model treats the windway as a simple rectangular
  orifice.** Real flue-pipe voicing has secondary loss effects (boundary-
  layer friction in a very thin slit, jet contraction) a bare Bernoulli
  model doesn't capture — the explicit safety margins are sized to absorb
  that kind of real-world discrepancy, not to match a research-grade flow
  simulation.
- **`crank_rpm`, `feeder_count`, bellows stroke height, and reservoir
  working height are all labeled assumptions**, exposed as parameters so
  a real build's measured numbers can be fed back in, not measured or
  sourced constants themselves.
- **No physical prototype has been built yet.** Every number above comes
  from the real generator run against the project's example
  configurations, hand-spot-checked against the generated SVGs — not
  checked against an actual assembled bellows and reservoir holding
  pressure in the real world. The test procedure in *Tuning and
  Verification* is exactly the step that would close that gap.
