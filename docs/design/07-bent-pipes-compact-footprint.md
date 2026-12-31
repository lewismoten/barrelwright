# Bent pipes: fitting large pipes in a small case

Direct response to wanting 30°, 45°, 60°, and 90° bent pipes so a long bass
pipe can fit a compact, chest-wearable or cart-mounted case. This is a
well-documented organ-building technique (mitering), not an invention needed
from scratch — but it has three real engineering costs that have to be
accounted for, matching exactly the three things flagged: pitch/pressure
correctness at the bend, continued tuning access, and continued individual
removability. Sources (all free/public — a peer-reviewed acoustics paper and
public organ-building references, consistent with the IP policy in
`docs/research/sources.md`): John W. Coltman, "Compensating for miter bends
in cylindrical tubing," *J. Acoust. Soc. Am.* 121(5), 2007; Craftsman Pipe
Organs, "Why Pipes Are Mitered"; a 2000 Mechanical Music Digest post
discussing bend angle choices in small hobby organs generally (public forum
discussion, not anyone's paid plan).

## Why a bend isn't acoustically free

A miter bend doesn't just change the pipe's shape — it **acoustically
shortens** the air column versus its physical (measured-along-centerline)
length. Coltman's measurements: the air's vibratory motion "cuts the corner"
at a bend, concentrating flow toward the inside of the turn, which reduces
the column's effective inertance. For a sharp 90° miter bend in round
tubing, this shortens the effective acoustic length by a factor of about
0.61× the tube's internal diameter — a real, measurable, non-negligible
effect, not a rounding error.

**What this means for our flat-panel square pipes**: the physics is the same
shortcut-around-the-corner effect, but Coltman's exact correction factors
were measured for round tubing, not our square flat-panel cross-section, so
we cannot just plug in his numbers unchanged — we have to extrapolate them,
clearly labeled as an engineering approximation, and verify by ear/tuning
jig rather than trust the number blindly. Our rule, pending real-world
verification once a bent pipe is actually built and tested:

```
bend_shortening_mm ≈ 0.6 × width_mm × (bend_angle_degrees / 90)
```

— i.e. we scale Coltman's documented ~0.6×ID sharp-90° figure linearly down
by bend angle for 30°/45°/60°, since a shallower turn disturbs the flow
less. **This is a stated assumption, not a measured fact** — linear scaling
by angle is a reasonable first guess, not something the cited paper proves
for anything other than 90°. `tools/pipe_scale` should (not yet built —
tracked in `docs/progress.md`) subtract this amount from a bent pipe's
`sounding_length_mm` before adding the existing voicing margin, and the
tuning-jig procedure should flag bent pipes for extra trim-and-recheck
passes specifically because this correction is the least certain number in
the whole calculation chain.

## Why two shallower bends beat one sharp bend

The 2000 MMDigest forum post is directly on point: one hobby organ designer
reports using sharp 90° miters for bass pipes "with a view to simplicity for
the first-time organ builder," while another describes deliberately using
**two 45° bends close together** instead of one 90° bend — same overall
footprint and the same inside-corner turn, but the outside of the pipe bends
in two shallower stages, reported as better tone. This matches Coltman's own
finding that **a double (shallower) bend's compensation is more predictable
and controllable than a single sharp one** — rounding/compensating two mild
corners is easier to get right than one sharp one. **Our default for every
bend angle 30°–90°**: build it as two bends of half the total angle each
(e.g. a 90° turn = two 45° miters in close succession, a 60° turn = two 30°
miters), not one sharp miter — this is a real, documented, better-sounding
technique that costs nothing extra to adopt (same cut count either way for
our flat-panel pipes) and directly serves the "fit a large pipe in a small
case" goal without the single-sharp-bend tone complaint.

## An internal deflector at the bend (compensating the bend)

Coltman's compensation methods for round tubing (a rounded card insert, a
beveled miter face) all do the same thing: **smooth the inside corner so the
flow doesn't see a sharp discontinuity**, which both restores more of the
"lost" acoustic length and reduces turbulence noise at the joint. For our
square flat-panel pipes, the direct analog is **a small triangular deflector
glued into the inside corner of each miter joint**, its face angled to
continue the air's path smoothly through the turn rather than letting it
slam into a flat inside wall — cut from the same panel material as the pipe
body, at every material tier (a folded cardboard triangle in the trash tier,
a laser-cut plywood or 3D-printed wedge in the makerspace tier). This is our
own adaptation of Coltman's documented principle to a square cross-section,
not a copied part, and like the shortening formula above, it should be
treated as "do this, then verify on the tuning jig" rather than assumed
exactly correct on the first try.

## Keeping tuning accessible on a bent pipe

The rule: **the screw-driven tuning mechanism from `docs/design/06-pipe-
tuning-mechanisms.md` always lives in a straight segment that has its own
case-wall access**, never inside or past a bend from the outside. Concretely:

- **Open pipes**: the sliding-cover tuning mechanism sits at the pipe's
  physical top (the end farthest from the mouth) — so any bend goes between
  the mouth and the tuning segment, and the tuning segment itself is the
  last straight run, oriented so it points toward an accessible case face.
- **Stopped pipes**: the stopper assembly's leadscrew carriage needs its own
  straight run with the turning handle reachable from outside the case —
  if the stopper's natural position (near the pipe's physical top) ends up
  on the far side of a bend from the case's accessible face, route the
  leadscrew's actuating rod straight through to an accessible face rather
  than bending the whole stopper assembly with the pipe. This is a real
  added part (a rod passing alongside or through the bend to an external
  turning point) — worth the extra part specifically so tuning never
  requires partially disassembling the pipe to reach.
- **Either way, the mouth/foot/windway segment itself is never bent** — per
  `docs/research/02-pipe-acoustics-and-scaling.md`, the windway gap and
  mouth geometry are the two genuinely voicing-sensitive dimensions in the
  whole pipe, and introducing a bend's turbulence right at the mouth would
  directly undermine the one part of the pipe we can least afford to get
  wrong. Bends only ever occur in the body, above the mouth.

## Keeping a bent pipe individually removable

A bent pipe has an L- or Z-shaped footprint instead of a straight one, which
changes two things from the straight-pipe pipe-rack design in
`docs/design/02-build-stages.md`:

1. **The rack notch/socket is shaped to each pipe's actual footprint.**
   Since every bent note's exact bend position comes from the same config-
   driven generator as everything else, the rack layout can be generated
   per-note rather than needing one universal straight slot — this is a
   natural extension of the existing "notched rail, not glued" design, not
   a redesign of it.
2. **The miter joint itself is a demountable coupling, not a glued seam.**
   A threaded collar, a pair of latch clips, or a friction-fit sleeve at
   each miter (material-tier-appropriate — a hose-clamp-style collar at the
   trash/hardware tier, a snap-fit 3D-printed collar at the makerspace tier)
   lets a bent pipe be **removed from the case in straight segments** when
   its full bent shape doesn't have a clear removal path, then reassembled
   on the tuning jig outside the case. This is the same "mechanically
   retained, not permanently glued" principle already used for gaskets and
   the pressure-box lid (`docs/design/02-build-stages.md`), applied to the
   miter joint for the same reason: serviceability shouldn't require
   destructive disassembly.

## What this changes in the rest of the project (tracked in `docs/progress.md`)

- `tools/pipe_scale` needs a `bend` config per note (angle, position along
  the body) and the shortening-correction math above — not yet built.
- The pipe-rack and case-layout designs need per-note footprint generation
  for bent notes — not yet built.
- The three.js viewer's pipe geometry (in progress via the current viewer
  work) should be ready to render an L/Z-shaped pipe once bend data exists,
  but bent-pipe geometry is explicitly **not** in the current viewer pass's
  scope — straight boxes first, bends are a follow-on.
