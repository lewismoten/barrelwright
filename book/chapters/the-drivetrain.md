# The Drivetrain

One hand, turning one crank unevenly, has to turn into a barrel or roll
advancing at a musically steady rate. This chapter covers
`tools/drivetrain` — the crankshaft, flywheel, gearing, and clutch
mechanism between the hand and the wind system/program reader — and the
honest trade-off its own sizing math exposes rather than hides.

## The problem, precisely

Human cranking is not steady: grip changes, arm-angle leverage changes
over a revolution, fatigue, and simple inattention all make instantaneous
crank torque and speed wobble. If the barrel or roll were rigidly geared
1:1 to the crank with no buffering mass, every one of those wobbles
becomes an audible tempo hiccup — and because wind pressure in a
crank-driven instrument can track cranking effort, a tempo wobble can
become a pitch wobble too. This is the single most frequently cited
failure mode in hand-cranked organ commentary: operators are explicitly
taught to crank at an even speed, precisely because the mechanism alone
doesn't eliminate the problem, only damps it.

## The documented real-world fix: mass and gearing, not electronics

Two independent, free public sources describe the exact same mechanism
used on real hand-cranked barrel and street organs. Wikipedia's "Barrel
organ" article states plainly that a worm gear on the crankshaft turns
the barrel slowly; a Carousel Organ Association of America journal
article on Dutch street organs describes them as "pumped by a hand crank
on a large fly-wheel." A worm gear is a large, fixed reduction ratio that
averages out short torque fluctuations before they reach the barrel, and
it's inherently self-locking — the barrel can't coast or run away
independently of the crank the way a plain spur-gear train could. A 1998
Mechanical Music Digest builder thread gives the plain-language version:
"if you have a wheel (to be more precise, a flywheel), then the wheel
will always keep some energy if you decrease the power to it for a
moment."

This project's default mechanism matches all three sources: **a flywheel
on the crankshaft, feeding a fixed-ratio gear or pulley reduction to the
barrel or roll.** No electronics, and it directly addresses the physics —
an under-massed shaft with no reduction has no energy reservoir to draw
from between crank strokes.

![Hand crank, flywheel, and worm gear to the barrel drive](../images/fig-crank-flywheel.svg)

## The sizing math, and why the honest numbers are heavier than expected

`tools/drivetrain/sizing.py` uses standard, widely published mechanical-
engineering relations for flywheel sizing against a cyclic energy
fluctuation — not anything organ-specific:

- **Coefficient of speed fluctuation**: `Cs = (ω_max − ω_min) / ω_mean`.
  Published design targets run from about 0.002 for precision machinery
  up to 0.05–0.2 for something like a punch press — "how steady does this
  need to be" is itself a real engineering choice with a documented range.
- **Required inertia**: `I = ΔE / (ω_mean² · Cs)`.
- **Flywheel mass**: a solid disc needs `m = 2I/r²`; a thin rim or hoop
  (mass concentrated at the rim, the trash-tier weighted-bicycle-rim
  design) needs only `m = I/r²` — **half** the mass of a solid disc at the
  same radius for the same inertia, which is why "put the heavy stuff at
  the rim, not the center" is the standard cheap-flywheel trick, and why
  this project's own disc designs do exactly that at every tier.
- **Crankshaft diameter**: standard torsion-shaft sizing,
  `d = (16·T·SF / (π·τ_allow))^(1/3)`, applied separately per material
  tier — a scavenged wood dowel and a hardware-store steel rod
  legitimately come out very different diameters under the same formula,
  because their allowable shear stress is genuinely different.

A musical-interval unit, **cents** (`cents = 1200·log2(f2/f1)`), connects
this abstract fluctuation coefficient to something audible: a builder
picks a tolerance like "keep wobble under about 10 cents" and the tool
converts that into the `Cs` it implies, rather than requiring a guess at
a dimensionless number directly.

Running the project's own defaults at a 60 rpm mean crank speed gives a
required flywheel inertia around 0.68 kg·m², and at an 18cm rim radius, a
rim-style flywheel mass around **21 kilograms** — heavier than a
hand-held busker organ would want, and genuinely surprising on first
look. **This is not a bug in the formula; it's the real physical
consequence of slow, low-power hand-crank speed**: at a low rotational
speed, even a loose tolerance forces a comparatively large required
inertia, and a small-radius disc then needs real mass to supply it. The
project's own defaults deliberately use a loose tolerance (60 cents, in
the "moderate variation acceptable" range of the flywheel literature, not
precision-machine territory) specifically to match the documented
real-world reality that a hand-cranked instrument doesn't eliminate
wobble, only damps it.

A builder facing this trade-off genuinely has three options, each
correct for a different build, not one "right" answer:

1. **Accept more wobble** (a higher cents tolerance) to keep the flywheel
   light and small — the right call for a chest-worn or light cart build.
2. **Accept a bigger and/or heavier flywheel** — a larger radius reduces
   required mass by the square, which is the documented large-flywheel
   precedent on full-size Dutch street organs, appropriate for a
   stand- or cart-mounted build.
3. **Add a centrifugal governor** for tight tolerance without the mass
   penalty (see below) — documented, not built.

## The documented upgrade path: a real centrifugal governor

Flywheel plus gearing only damps fluctuation — it doesn't hold an exact
rate independent of average cranking speed. For tighter tolerance, a true
speed-regulating governor is a separate, historically real mechanism. US
Patent 648,193 (filed 1899, granted 1900), "Speed-Governor," states its
purpose directly: an "improved construction of a speed-governor which is
especially adapted for the use of street-pianos and barrel-organs,
whereby the speed of the same during the playing of a tune is maintained
uniform." Its mechanism is a classic flyball/centrifugal governor — the
same family as a Watt steam-engine governor — weighted balls on pivoted
arms that fly outward past a target speed and mechanically engage a
friction brake to bleed off the excess. This is a real, patented,
purpose-built add-on for exactly this instrument class, documented here
as the upgrade path for a builder who wants tighter tempo stability than
flywheel mass alone can give — not adopted as this project's default,
because it adds moving parts (pivoted flyweights, a friction brake band,
a return spring) for a benefit the base kit's goals don't require.
`tools/drivetrain/sizing.py` models the flywheel-and-gearing default; the
governor is flagged as a documented but unbuilt future stage.

## Verifying the crank before connecting any pipes

The same staged-isolation principle used everywhere else in this project
applies here: verify the crank/drivetrain assembly entirely on its own,
with no wind system or pipes attached, before trusting it. The test is a
**stroboscope or marked-disc RPM check**, using a single mark already
printed on every generated drive disc:

1. Crank at a comfortable, deliberately *uneven* pace for several
   seconds — the point is to stress-test the flywheel and gearing's
   smoothing, not to crank perfectly.
2. Film the marked disc with a phone's slow-motion camera for a fixed
   time window and count how many times the mark passes a fixed reference
   point, or use any of several free phone apps that implement the same
   camera/strobe-freeze principle, to read RPM directly.
3. Record RPM at the barrel-side output shaft across at least three
   deliberately uneven cranking runs. The run-to-run spread, converted
   back to cents, should stay under the value this generator computed
   for the chosen tolerance — if it doesn't, the flywheel or gearing
   choice needs revisiting before any pipes are built against it.

This technique — a phone's rolling-shutter frame sampling "freezing" a
mark on a disc spinning at or near a simple multiple of the frame rate —
is the same principle as a traditional strobe tachometer, confirmed
accurate by an independent comparison against a commercial reference
instrument, and costs nothing beyond a phone.

## What's verified, and what's still open

- **Verified**: every formula's known physical relationships — a rim
  flywheel needing exactly half a solid disc's mass for the same inertia;
  tighter tolerance and higher energy fluctuation both raising required
  inertia; higher mean speed lowering it; diameter scaling correctly with
  allowable shear stress — checked against the project's own tests, and
  the generator run against its default configuration to produce real
  cut files.
- **Not built**: the centrifugal governor part itself (documented design
  only); a connecting-rod-length or hose-barb generator, which would need
  bellows-stroke geometry from the wind system as an input and hasn't
  been wired up yet; and, as with every other mechanical subsystem in
  this book, no physical prototype has been built or measured against
  these numbers. The stroboscope test above is how that verification
  happens once a real crankshaft and flywheel exist — it hasn't been run
  against real hardware yet.
