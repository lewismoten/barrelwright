# Research: known failure modes and lessons (forum/article commentary)

This file distills publicly posted commentary — Mechanical Music Digest
archives, the melright.com Busker Organ articles, the Busker Organ Forum
(Tapatalk), and Paul Senger's COAA article — about what actually goes wrong
building small hand-turned organs in this family, specifically the John Smith
organ since that's the design Lewis has first-hand, paid, unusable-plans
experience with. Per the IP policy in `sources.md`, nothing here is a
dimension or drawing from the plans themselves — only publicly discussed
*problems and lessons*, which we treat as general craft knowledge and apply as
our own independent design decisions below.

## What builders and even the designer said went wrong

1. **Plans mixed metric and imperial units, were drawn freehand/by ruler and
   circle template (no CAD), and left some dimensions as "cut to fit."**
   Multiple builders (MMDigest 1999, 2001; Senger/COAA) describe getting
   "bogged down," needing to e-mail the designer or other builders to resolve
   ambiguity, and one called the plans "a fraud" over how undocumented key
   steps were. **Our answer**: every dimension in this project comes from one
   config file through one formula (`02-pipe-acoustics-and-scaling.md`) and is
   emitted as an exact vector file — there is no "cut to fit" step for any
   part this project generates.
2. **The designer himself (John Smith, in a 2001 MMDigest post) said only two
   dimensions in his organ were actually critical: the windway air-slit
   (set with a cardboard shim) and the mouth cut-up height (adjusted by ear
   while cranking) — "everything else is made to fit as you go along."** This
   matches the acoustics: cut-up and the air-slit gap are voicing-sensitive,
   everything else (body length beyond sounding length, panel thickness) has
   real tolerance. **Our answer**: we still compute every dimension precisely
   (removing ambiguity costs nothing), but we treat cut-up and windway gap as
   the two values the tuning jig exists to set *by ear/by gauge at assembly
   time*, not values to simply cut to a calculated number and trust — see
   `jigs/tuning-jig.md`.
3. **Revised plans added a hardwood cap/lip over the original balsa
   languid/lip after balsa proved to wear and leak too easily** (MMDigest
   1999). **Our answer**: in the materials matrix, any pipe body material —
   including cardboard — gets a harder reinforcing strip specifically at the
   lip/languid edge, the one place that takes physical wear and needs a crisp
   edge for the airstream to split cleanly.
4. **"If you build according to the plans, the crankshaft bangs into the
   pressure box"** (MMDigest 2001 review) — a geometry clearance that wasn't
   checked against the actual crank throw. **Our answer**: the crank-drive
   stage design must derive its pressure-box clearance from the configured
   crank throw/radius as a computed check, not a fixed assumed gap — see
   `02-build-stages.md`, crankshaft stage.
5. **Weatherstripping used as gaskets compresses and fails quickly, and old
   adhesive residue then prevents a proper leather gasket replacement**
   (same review). **Our answer**: gasket surfaces in this design use a
   mechanically-retained (screwed or friction-fit channel) gasket strip, not
   a permanently-glued one, specifically so a worn gasket can be swapped
   without residue removal — see the pressure-box-lid and connecting-rod
   stages.
6. **Bass pipes had to be mitered to fit the case, with no angles/lengths
   given, forcing repeated rebuilds.** **Our answer**: this project's pipes
   are flat-panel rectangular boxes with no miter joints at all (a design
   choice, not inherited from any specific plan) — the case layout stage
   instead solves bass-pipe fit by case *width*, computed from the actual
   pipe-width table the config produces, never by angling a pipe.
7. **A roll-punch indexing plate was built to different hole spacing than the
   organ's own tracker bar** — two separately-drawn tools disagreeing on one
   dimension that must match exactly. **Our answer**: this is the strongest
   argument for a single config-driven generator in the whole research set.
   Tracker/valve spacing is one config value; it drives the tracker-bar
   generator, the roll/MIDI punch-pattern generator, and the pipe-rack layout
   from the same number, so they cannot drift apart the way two independently
   hand-drawn sheets can.
8. **Larger (bass) pipes need noticeably wider tracker holes and feed tubing
   than treble pipes, and plans historically under-specified this per note**
   (multiple forum threads asking "what size tubing for pipe N"). **Our
   answer**: `tools/pipe_scale` computes a per-note minimum feed bore from
   each pipe's own air consumption, not a fixed size for the whole rank — see
   `03-materials-matrix.md`.
9. **"In a good organ [cut-up] will increase in a totally uniform way as the
   pipes get larger, if yours don't then something is not right"**
   (melright.com, "How to improve your John Smith organ") — a QA heuristic:
   plot cut-up (or any scale value) across the rank and it should be a smooth
   curve, not a human-drawing artifact with jumps. **Our answer**: because
   our values come from one continuous formula, this monotonic-smoothness
   property is automatic — and the tuning jig procedure (`04-tuning-and-
   verification.md`) includes "plot the rank and look for a smooth curve" as
   an explicit sanity check, since a jump still indicates *your build*, not
   the generator, has an error (wrong note assigned, bad length cut, etc).
10. **Documented common bellows failure causes**: cloth not wrapped tightly at
    hinge corners; leather valves not lying flat or incorrectly backed;
    rough/unsmoothed board under the bellows; valves catching the box side;
    a leaking spill/relief valve. **Our answer**: the bellows stage doc
    includes each of these as an explicit pre-assembly checklist item, and
    the test jig for that stage is built around the same staged isolation
    procedure described in that article: test each feeder blocked and
    isolated before connecting it to the reservoir, test the reservoir alone
    before connecting the pressure box, seal the tracker/valve openings and
    test the pressure box alone before connecting pipes — never debug a leak
    with everything assembled at once.
11. **A documented, low-cost leak-finding technique**: a short length of
    flexible tube held to the ear, the other end moved around the suspect
    area, amplifies the hiss of even a small leak. **Our answer**: adopted
    directly into `jigs/test-pressure-rig.md` as the primary diagnostic tool
    — it costs a few inches of the same fish-tank airline tubing the kit
    already uses elsewhere, no new part.
12. **Explicitly warned against**: submerging bellows in a bathtub to look
    for bubbles — damages leather/wood and doesn't reliably find the leak
    anyway. **Our answer**: the water-manometer + ear-tube method above is
    the specified test; the design docs flag dunking as a known-bad practice
    to avoid, not a method to offer as an alternative.
13. **MDF and similar boards were called out as especially leak-prone**
    because the material itself is porous even when the joints are
    perfect, and this isn't visually obvious. **Our answer**: the materials
    matrix requires an internal seal coat (thinned glue or equivalent) on any
    porous panel material — including cardboard — as a required finishing
    step for every wind-carrying part (bellows boards, reservoir, pressure
    box), not an optional upgrade.
14. **A modern builder (Busker Organ Forum, 2024) reported "I don't have
    enough air to play several pipes at once"** when using an undersized
    crank throw/weak motor — a direct real-world confirmation of this
    project's own "bellows must sustain multiple simultaneous pipes, including
    deep ones" requirement. **Our answer**: the bellows/crank-throw sizing in
    `03-wind-system-bellows-reservoir.md` is driven by worst-case simultaneous
    air demand specifically because of reports like this one, not just a
    guess at "probably enough."
15a. **Concrete period troubleshooting for "too loud" / "too soft" pipes**
    (John W. Hinton, *Practical Organ-Building*, 1881 — see
    `docs/research/09-historical-organ-building-literature.md` §1): if a
    wooden pipe speaks too loud, the period fix is to "plug the foot-hole
    with neat flat plugs" — i.e. shrink the feed bore, not touch the mouth
    or cut-up. If a pipe speaks too soft, check (in order) whether the foot
    bore itself is undersized/malformed, whether "chips [are] left in the
    throat of the pipe," and whether the stopper (for a stopped pipe) fits
    well — "ill-fitting stoppers are a fruitful source of defects... refit
    them in every case of doubt." **Our answer**: add these as explicit
    branches in the tuning-jig troubleshooting flow alongside the existing
    debris-check (item built from `07-builder-success-factors.md`) — loud
    and soft each have a different most-likely first thing to check,
    neither of which is "re-voice the mouth," which this project's
    captive-leadscrew/rabbet-registered design makes less easy to casually
    re-cut than a traditional freehand mouth anyway.

15. **The organ's original designer himself, replying to a builder's measurement
    question, explicitly said he traded traditional airway proportions for
    compactness** — restricting/mazing the bass airway on purpose to keep the
    instrument small while still getting a strong bass tone, rather than
    following standard scale fractions. This is a legitimate, known
    engineering trade-off (compact low-pressure airway shaping for strong
    bass in a small footprint), and we record it as a candidate refinement —
    not yet implemented — for the stopped bass pipes in a future revision of
    `tools/pipe_scale`, credited here as a generic, publicly-discussed
    technique rather than any specific measurement.

## What this means for the project, in one sentence

Nearly every documented failure in this design family is a **consistency or
verification gap** — two tools disagreeing, a dimension nobody checked, a
leak nobody isolated before final assembly — which is exactly what a single
config-driven generator plus a per-stage test jig is built to close.
