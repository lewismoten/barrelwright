# Pipe tuning mechanisms: choosing an easy-to-tune, stays-tuned design

Direct response to a real concern: a friction-held stopper or slide can work
loose under repeated handling — and a hand-cranked organ is handled, bumped,
and vibrated constantly, which is worse for a friction fit than an organ that
just sits still in a church. This doc picks a tuning mechanism for each pipe
type with that specifically in mind, grounded in documented pipe-tuning
practice (Craftsman Pipe Organs' tuning-device reference, Wikipedia's *Pipe
organ tuning*, PJM Organs' flute-stop notes — all general organ-building
knowledge, not anyone's paid plans; see `docs/research/sources.md`).

## What the research actually shows about stopper/slide drift

- **Properly fitted, leathered stoppers can hold for 50+ years** (PJM
  Organs) — drift is reported as a symptom of *worn or shrunk leather*, not
  an inherent flaw of a movable stopper. So "movable stopper" isn't the
  problem; "friction-only, no positive lock, aging material" is.
- **When a friction stopper does fail, it fails in one predictable
  direction**: a stopper that loosens tends to sink *deeper* into the pipe
  under gravity/vibration, which *raises* pitch (sharpens) — documented
  consistently (Seidel/Kothe, via Craftsman Pipe Organs). That's useful: if
  we accept some friction-fit stoppers in the cheapest tier, we know which
  way they'll drift and can design the fit to resist that specific direction
  more than the other.
- **Large pipes' tuning slides are explicitly clamped or taped**, not left
  on friction alone, specifically because a hand tap (or, in our case, a
  cranking vibration) that's fine for a heavy pipe can be enough to shift a
  big slide (Craftsman Pipe Organs, *The Contemporary American Organ*
  citation). **Our pipes are lighter and the organ is in constant motion**,
  which is a strictly harder version of the same problem — so we should not
  rely on friction alone anywhere in this kit, even at the small end where
  classic organs sometimes do.
- **Square/flat-panel open wood pipes historically weren't cone-tuned at
  all** (cone tuning is a round-metal-pipe-only technique) — they used a
  sliding wood/metal slot-cover or a hinged flap near the top. This maps
  directly onto our flat-panel pipe geometry (no round top to cone), which
  settles the open-pipe tuning method question for us without any new
  invention needed.

## Our design decision: positive mechanical lock, not friction alone

For both pipe types, default to a simple captive **leadscrew mechanism**
(a threaded rod/bolt through a fixed nut, turning a stopper or slide cover
along guide rails) rather than a pure friction fit:

- **Turning a screw to tune, instead of tapping/sliding something and hoping
  it stays**, is also just easier for a first-time builder to do correctly
  — no "how hard do I tap this" judgment call, and the research notes file
  flags exactly that kind of ambiguous instruction as a historical pain
  point (`docs/research/05-known-failure-modes-and-lessons.md`, item 2).
- **It can't creep from cranking vibration** the way a friction fit can,
  because a screw thread only moves when turned — this is the direct fix for
  the concern that prompted this doc.
- **It's cheap at every material tier**: a hardware-store bolt + wing nut +
  two fixed blocks (trash/hardware tier — a scavenged drawer-slide screw or
  even a long wood screw turned through a threaded wooden block works); a
  3D-printed leadscrew nut/carriage (makerspace tier).

### Stopped pipes (bass/mid range, per `stop_below_midi`)
A square wooden/cardboard stopper block, leathered or felt-wrapped for the
air seal (per the documented leathering practice — the seal, not the
friction, is what leather is actually for here), riding on a central
threaded rod. Turning the rod moves the stopper in (sharper) or out (flatter)
without ever relying on the leather's grip to hold position — the screw
holds position, the leather only seals.
- **Trash tier fallback**: a plain friction-fit leathered/felted stopper with
  no screw, accepted as a lower tier specifically *because* we now know its
  failure mode (drifts sharp over time) — document it as "check and re-seat
  slightly flatter than target every few sessions until it settles," not as
  a surprise.

### Open pipes
A sliding cover plate over a slot cut near the top of the front panel (the
historically standard device for open *wood* flue pipes, not a round-pipe
cone or sleeve), riding on the same captive-leadscrew principle as the
stopper — turning a screw slides the cover to lengthen or shorten the
effective top opening.

### Why not cone tuning, slides-by-friction, or tuning ears for this kit
- **Cone tuning** only applies to round metal pipe tops; our flat-panel
  pipes have no round top to deform, and cone tuning is documented as
  gradually damaging the pipe even where it does apply — wrong tool for this
  kit on both counts.
- **Friction-only slides/sleeves** are the exact mechanism the research
  shows needing clamps or tape on *large, heavy, stationary* organ pipes to
  resist occasional hand-tapping — our pipes are lighter and the whole
  instrument vibrates continuously, a harder case, so friction alone is a
  worse bet here, not a better one.
- **Tuning ears** (mouth-shading flaps) are a secondary fine-tuning device
  layered on top of an already-cut-to-pitch pipe in large organs, not a
  primary tuning mechanism — out of scope for a kit that wants one simple
  adjustment per pipe, not two.

## What this changes in the rest of the project

- `docs/design/02-build-stages.md`'s pipe stage and the tuning jig
  (`jigs/tuning-jig.md`) should describe turning a screw, not tapping or
  sliding a friction part — update those write-ups to match (tracked in
  `docs/progress.md`).
- `03-materials-matrix.md` needs a "tuning mechanism" part row (captive
  screw + stopper/slide hardware) alongside the pipe body rows — not yet
  added, tracked in `docs/progress.md`.
- `tools/pipe_scale` doesn't need to change: the screw mechanism adjusts
  around the computed target length, it doesn't change what that target
  length is.
