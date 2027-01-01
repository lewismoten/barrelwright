# Research: crank/drivetrain and speed regulation

## The problem, stated precisely

A barrel organ's barrel/roll has to advance at a musically steady rate (one
pin spacing = one time unit) regardless of how evenly the operator cranks.
Human cranking is *not* steady — grip changes, arm-angle leverage changes
over a revolution, fatigue, and simple inattention all make instantaneous
crank torque and speed wobble crank-to-crank and even within one revolution.
If the barrel/roll's position were rigidly geared 1:1 to the crank with no
buffering mass, every one of those wobbles becomes an audible tempo hiccup
and, because pipe pitch in some historical self-playing instruments (and in
any design where wind pressure tracks cranking effort) can also drift with
speed, a pitch wobble too. This is the single most frequently called out
failure mode in hand-cranked organ commentary (Maikstrings' barrel-organ
glossary entry: *"Turn a barrel organ's crank at as even a speed as
possible, since turning it too fast or too slow changes not only... cranking
speed"*) — operator technique is necessary but the mechanism should not rely
on it alone.

## The documented real-world fix: flywheel mass + gearing, not electronics

Two independent, non-paid sources describe the *same* real mechanism used on
actual hand-cranked barrel/street organs:

1. **Wikipedia's "Barrel organ" article** describes the standard
   mechanism directly: the crank turns a crankshaft; "offsets on the crank
   shaft cause bellows to open and close," a reservoir/regulator then
   "maintains a constant pressure" downstream of the bellows (already our
   wind-system design, `03-wind-system-bellows-reservoir.md`), and —
   critically for barrel speed — **"a worm gear on the crank shaft causes
   the barrel to rotate slowly"**. A worm gear is a large, fixed reduction
   ratio between crank and barrel; short torque fluctuations at the crank
   get averaged out proportionally to that ratio before they ever reach the
   barrel, and a worm drive is inherently self-locking (the barrel can't
   overrun or coast independently of the crank, unlike a plain spur-gear
   train), which prevents the barrel "running away" during a fast stroke or
   sagging during a slow one.
2. A Carousel Organ Association of America (COAA) journal article
   (Stanford-hosted PDF, *jan_feb-05.pdf*) describes full-size Dutch street
   organs the same way from the builder/restorer side: **"Dutch street
   organs are book-operated, pumped by a hand crank on a large flywheel,"**
   and separately notes that when an auxiliary DC motor is used instead of
   hand power, "the belt is slipped off the flywheel" to go back to hand
   cranking — i.e. the flywheel sits at the same drivetrain node whether the
   power source is a hand or a motor, confirming it's the mechanism's
   primary speed-smoothing element, not an afterthought.
3. A Mechanical Music Digest forum thread ("Hand-Cranked Organs — Practical
   Considerations," 1998.10.05.11) gives the plain-language mechanism from a
   builder's own explanation: **"Take a high gear or a low gear. If you have
   a wheel (to be more precise, a flywheel), then the wheel will always keep
   some energy if you decrease the power to it for a moment."** This is a
   forum-literate restatement of exactly the rotational-inertia energy-
   buffering principle this doc sizes below, and it explicitly pairs gearing
   choice with flywheel mass as the two knobs available to a builder.

**Design choice for this project: a flywheel on the crankshaft (sized by the
rotational-inertia math below) feeding a fixed-ratio gear/pulley reduction
to the barrel/roll**, matching all three sources above. This is the
documented default on real hand-cranked barrel and street organs, needs no
electronics, and is the simplest mechanism that actually addresses the
physics of the problem (an under-massed shaft with no reduction has *no*
energy reservoir to draw from between crank strokes).

## The documented upgrade path: a true centrifugal governor

Flywheel + gearing only *damps* fluctuation — it does not hold an exact rate
regardless of average cranking speed (crank faster on average, on most of
these designs, and the barrel still runs faster on average; the flywheel
evens out the wobble *within and across* strokes, it doesn't decouple mean
rate). For tighter tolerance, a true speed-regulating governor is a
separate, also-real, historically documented mechanism. US Patent 648,193
(filed 1899, granted 1900), "Speed-Governor," states its purpose directly:
**"My invention relates to an improved construction of a speed-governor
which is especially adapted for the use of street-pianos and barrel-organs,
whereby the speed of the same during the playing of a tune is maintained
uniform."** Its mechanism is a classic flyball/centrifugal governor (the
same family as a Watt steam-engine governor): weighted balls on pivoted arms
fly outward as speed rises past the target, and that outward motion
mechanically engages a brake/friction element that bleeds off the excess,
holding the driven shaft's speed within a band regardless of how much faster
the input is turned. This is a real, patented, purpose-built add-on for
*exactly* this instrument class — it is documented here as the upgrade path
for a builder who wants tighter-than-flywheel tempo stability, not adopted
as this project's default, because it adds moving parts (pivoted flyweights,
a friction brake band, a return spring) for a benefit (tempo independent of
absolute cranking rate, not just smoothed) the base kit's goals do not
require. `tools/drivetrain/sizing.py` models the flywheel+gearing default;
the governor is flagged as a documented but unbuilt future stage.

## Rotational-inertia / flywheel-sizing formulas (used directly in sizing.py)

These are standard, widely-published mechanical-engineering formulas for
sizing a flywheel against a cyclic energy fluctuation — not specific to any
organ plan, found consistently across multiple independent educational
sources (mechguru.com's "Flywheel Design Calculation," Engineers Edge's
"Flywheel Mass Size Design Equation," and the worked-example calculators at
1stop.tools and mechsimulator.com, all agreeing on the same relations):

- **Coefficient of speed fluctuation**: `Cs = (ω_max − ω_min) / ω_mean`
  (equivalently with N in rpm). Published design targets run from `Cs ≈
  0.002` for precision machinery up to `Cs ≈ 0.05–0.2` for punch presses —
  i.e. "how steady does this shaft need to be" is itself an engineering
  choice with a documented range, not a fixed constant.
- **Energy fluctuation vs. required inertia**: `ΔE = I · ω_mean² · Cs`,
  rearranged `I = ΔE / (ω_mean² · Cs)` — the flywheel's moment of inertia
  needed to absorb one cycle's energy swing `ΔE` while keeping the speed
  swing within `Cs`.
- **Stored kinetic energy**: `E = ½ I ω²` (rotational analog of `½mv²`).
- **Solid disc**: `I = ½ m r²` → `m = 2I / r²`.
- **Thin rim/hoop** (mass concentrated at the rim, e.g. a weighted
  bicycle-wheel-style disc): `I ≈ m r²` → `m = I / r²` — for the *same*
  required inertia, a rim-style flywheel needs **half** the mass of a solid
  disc at the same radius, which is why "use the heaviest stuff at the rim,
  not the center" is the standard cheap-flywheel trick (and directly informs
  the trash-tier bicycle-rim disc chosen below).
- **Hoop/rim stress** (checks a flywheel isn't at risk of flying apart,
  relevant mainly at trash-tier speeds where rim material/fastening is
  unknown): `σ ≈ ρ v²` where `v = ω r` is rim speed and `ρ` is material
  density.

## Connecting pitch-wobble tolerance to an actual engineering target

`Cs` is an abstract number; this project needs a concrete target for "how
steady is steady enough" expressed in something audible. Cents (the
standard musical-interval unit, `cents = 1200·log2(f2/f1)`) is a public-
domain musicological convention (same one already used for Helmholtz
notation in `docs/design/08-...md`). A symmetric speed swing of `±Cs/2`
around the mean implies a peak pitch deviation of approximately
`1200·log2(1 + Cs/2)` cents. `sizing.py` inverts this so a builder picks a
musically-meaningful tolerance (e.g. "keep wobble under ~10 cents, below
most casual listeners' just-noticeable pitch difference") and gets the
`Cs` that implies, rather than guessing a dimensionless fluctuation
coefficient directly. The JND figure itself is general, long-established
psychoacoustic knowledge (on the order of 5–20 cents depending on listener
training and tone duration), not sourced from any organ-specific plan.

## Crankshaft diameter: standard torsion design, not invented

A shaft in pure torsion fails in shear; the standard machine-design
relation between transmitted torque `T`, shaft diameter `d`, and the
material's allowable shear stress `τ` is `τ = 16T / (π d³)`, rearranged for
design: `d = (16 · T · SF / (π · τ_allow))^(1/3)`, where `SF` is a safety
factor. This is a textbook solid-mechanics result (not organ-specific) that
`sizing.py` applies directly to the crankshaft using an estimated sustained
hand-crank torque and a chosen shaft material's allowable shear stress (the
module takes the material's allowable stress as a config input rather than
hard-coding one specific material's number, so trash-tier wood dowel and
hardware-tier steel rod both run through the same formula with their own
honestly-different allowable stress).

## Build-stage verification: stroboscope/marked-disc RPM check, before connecting pipes

The brief asks for a way to verify the crankshaft/barrel turns at the right
steady rate *before* any pipes are connected — i.e. a standalone mechanical
test, same spirit as the existing staged-isolation testing philosophy in
`05-known-failure-modes-and-lessons.md`. The classic, genuinely low-cost
technique for this is the **stroboscope effect against a single marked
point on the spinning disc**, confirmed as accurate and commonly used by
several independent, free sources:
- A phone camera's rolling/global shutter sampling a scene at a fixed frame
  rate will "freeze" a mark on a disc spinning at (or at a simple multiple
  of) that frame rate — the same principle as a traditional xenon-strobe
  tachometer, just using the camera's own frame sampling instead of a
  flashing light. Timbrica's free "Strobe Tachometer" web tool documents
  exactly this (camera-marker mode, printable stroboscope disc mode, and a
  phone-gyroscope mode as a cross-check), and the "RPM Meter: Stroboscope"
  and "Strobe Light – RPM Meter" phone apps (Google Play) implement the same
  idea as a simple consumer tool: mark the rotating part, adjust a strobe/
  frame rate until the mark appears to stand still, read the RPM off the
  dial.
- A Reddit audiophile thread independently confirms accuracy: a user
  compared an iPhone's slow-motion camera mode (which exposes the same
  strobing artifact against a printed stroboscope disc) directly against a
  commercial KAB Speedstrobe reference instrument on a turntable and found
  the two agreed closely.
- A from-scratch LED stroboscope build (YouTube, "Make your own LED
  Stroboscope") documents the same principle built with a 555 timer or
  microcontroller for builders who'd rather not rely on a phone, confirming
  this is a generic, well-understood technique, not tied to any specific
  commercial product.

`docs/design/10-drivetrain-generator.md`'s build-stage test/jig section
specifies marking one tooth/spoke on the crankshaft's own drive disc (no
extra part needed) and using any of the above free methods — a phone's slow-
motion camera counting marked-disc passes over a fixed time window is the
simplest version and needs no app at all, just a stopwatch and frame
counting, which this doc calls out as the zero-cost fallback.
