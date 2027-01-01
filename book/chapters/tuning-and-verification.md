# Tuning and Verification

## Principle: isolate before you integrate

The single biggest cause of undiagnosable problems in this instrument
family, across decades of public builder commentary, is testing
everything assembled at once. Every build stage described elsewhere in
this book has its own isolated test for exactly that reason — a leak or a
flat pipe should be caught at the stage that caused it, never discovered
for the first time at final assembly, when it could be any of five
different causes. Don't skip a stage's test because "I'll catch it
later"; by then you can't tell which one it was.

## Pitch verification

1. Compute the expected frequency for the pipe's assigned note — the
   pipe generator prints this directly in its output.
2. Mount the pipe in the tuning jig (below), fed with constant air at the
   configuration's target pressure — the real reservoir if it's built
   yet, otherwise the pressure-test rig described later in this chapter.
3. Compare against a reference pitch: a phone tuner app, a cheap
   electronic tuner, or — the zero-cost option — another already-tuned
   instrument or a tuning fork.
4. Trim length in small increments. Never retune by ear and memory alone;
   cut a little, retest, repeat, then seal the cut end once you're there.
5. **Smoothness check across the rank**: once several pipes in a row are
   tuned and voiced, lay them in note order and sight down the cut-up
   line, or plot cut-up against note number. It should curve smoothly. A
   visible jump flags one specific pipe to recheck — this is the direct,
   non-proprietary version of a documented builder QA heuristic: "in a
   good organ, cut-up will increase in a totally uniform way as the pipes
   get larger; if yours don't, something is not right." Because this
   project's values all come from one continuous formula, that
   smoothness is automatic — a jump points at *your build*, not the
   generator.

### Listening in order, and troubleshooting what you hear

A much larger, longer-established community — pipe-organ and player-
piano restoration — gives this project better diagnostic structure than
barrel-organ sources alone offer. Two things worth adopting directly:

- **Scope before you diagnose.** First note whether a problem is isolated
  to one pipe or affects a whole rank — that alone separates a per-pipe
  problem (dirt, a bad seal, a bent mouth) from a systemic one (wind
  supply, a shared valve, a tracker-bar blockage) before touching
  anything.
- **A symptom-to-cause table**, adapted from professional voicing
  literature: late speech or a "chiff" at the start of a note usually
  means the languid sits too low or the lips are too close; a dull,
  stuffy tone usually means the mouth is too small; overblowing or
  doubling the octave usually means the mouth is cut too high or the wind
  is too strong; pitch wandering during play usually means an unstable
  languid, wind-pressure fluctuation, or temperature drift.
- **Listen in this order** once a rank is voiced and assembled: speech
  cleanliness, then pitch steadiness, then tone balance, then consistency
  pipe to pipe, then stability as wind conditions change — in that order
  specifically, because a later symptom (tone balance) can be a false
  trail if an earlier one (unsteady pitch) is the real problem.

### Two concrete, period-documented fixes for "too loud" or "too soft"

An 1881 primary source, John W. Hinton's *Practical Organ-Building*,
gives concrete troubleshooting still worth following today: if a pipe
speaks too loud, the fix is to plug the foot-hole with neat flat plugs —
shrink the feed bore, not touch the mouth or cut-up. If a pipe speaks too
soft, check three things in order: whether the foot bore itself is
undersized or malformed, whether chips are left in the throat of the
pipe, and whether the stopper (for a stopped pipe) fits well — "ill-
fitting stoppers are a fruitful source of defects... refit them in every
case of doubt." Neither fix is "re-voice the mouth," which this project's
captive-leadscrew, rabbet-registered design makes deliberately harder to
casually re-cut than a traditional freehand mouth anyway.

### Don't let a single pipe's sound disappoint you

Multiple independent builders report the same reaction: one pipe blown
alone sounds thin and unimpressive, and it's only in combination with
others that it "becomes magical." A first-time builder shouldn't conclude
their first voiced pipe is wrong just because it sounds underwhelming
solo — the acceptance criterion is that it speaks promptly, holds pitch,
and doesn't hiss or choke, not that it sounds impressive by itself.

### Before touching cut-up or windway gap: check for debris

The single most common, entirely non-destructive cause of bad pipe
speech is debris — splinters, sawdust, or glue squeeze-out partially
blocking the windway, causing turbulence that can look exactly like a bad
voicing decision. Blow out and visually inspect the windway (hold the
foot up to a light and look straight down the slit) before adjusting
cut-up or windway gap at all — it's free, reversible, and catches a
surprisingly common problem.

## The tuning jig

A simple fixture that holds one pipe upright, fed with constant air, so
it can be tuned before the pipe rack, bellows, or case exist — and
re-tuned later without pulling anything else apart.

- **Base**: a flat board with a hole or notch sized to the pipe foot's
  bore, matching the same foot-locating design used in the permanent
  pipe rack, so jig behavior matches final installation behavior.
- **Air inlet**: a short length of the same hose or tubing the eventual
  hose-connections stage will use, so bore effects stay consistent
  between jig-tuning and final installation.
- **Mounting**: a scrap-wood or cardboard-tube stand, or simply a clamp
  at a table edge — this part has essentially no tolerance requirement.

Before first voicing, turn the tuning leadscrew through its full travel
by hand to confirm it moves freely with no binding — a screw that's hard
to turn under air pressure invites exactly the "how hard do I force this"
judgment call the leadscrew mechanism (see *The Pipes*) was chosen to
avoid. The trash-tier friction-only fallback (no screw) is seated by
hand instead, and should be expected to drift sharp over time and
re-checked more often than a screw-driven pipe.

![A pipe in a simple jig, fed by a hand pump or bucket](../images/fig-tuning-jig.svg)

## The constant-pressure test rig

Supplies steady, known-pressure air before the bellows and reservoir
exist, and doubles as the leak-isolation and measurement tool for every
pressure-box-style test in the other build-stage chapters.

- **Trash/thrift tier**: a turkey-baster bulb, a bicycle hand pump with
  the check valve removed, or a thrift-store blood-pressure-cuff bulb,
  feeding a small inline reservoir (a party balloon, or a waxed carton
  with a weighted flap) to smooth the pulses close to steady. Good enough
  for single-pipe tuning and small leak checks; not steady enough to
  trust for multi-note chord verification.
- **Hardware tier**: a cheap aquarium air pump feeding a small sealed
  surge tank (another carton, or a mason jar with a two-hole lid), then
  out through a flow restrictor to set pressure. Steady enough for
  reservoir hold-time tests and chord verification.
- **Steadiest tier — a water-sealed bucket "gasometer"**: two buckets,
  one inverted and partly submerged in the other's water, is a miniature
  gasometer — the same working principle as the Hydraulis, the ancient
  water organ described in Hero of Alexandria's *Pneumatics*, and the
  same device used industrially for over a century to store gas at a
  steady pressure. Pressure is set purely by weight divided by area, the
  exact same formula used for a weighted reservoir top elsewhere in this
  book — add or remove weight on the floating bucket to dial in an exact
  target pressure, with no valve or pump speed to fuss over, and it
  genuinely cannot overshoot pressure the way a pump-fed surge tank can
  if a flow restrictor is misjudged. A modern hobbyist build log
  documents doing almost exactly this to pressure-test a toy pipe organ,
  independent confirmation this works at this project's exact scale, not
  just at industrial gasometer scale. Two buckets run in tandem (one
  sinking while the other rises) give continuous supply for longer tests;
  a self-refilling "trompe" variant (entraining air into falling water via
  Bernoulli's principle) is a documented, fun, but optional upgrade, not
  something to build before the simple hand-pushed version proves the
  rest of the rig works.

### Required at every tier: a water-column pressure gauge

A clear length of tubing taped vertically to a ruler, bent into a U,
half-filled with water, with one end connected into the air path via a
T-fitting. The height difference between the two water columns, in
millimeters, **is** the pressure in millimeters water column — the exact
unit every wind-system calculation in this book uses. This is the
cheapest accurate pressure gauge possible, needs no calibration, and
should be built before testing any wind-carrying stage at all. Its design
is independently confirmed as the actual 19th-century standard technique
by Hinton's 1881 text, which describes and sketches the identical
bent-glass-tube manometer.

### Finding a leak: the ear-tube method, and a second method for pinpointing

A roughly 30cm length of flexible tubing, one end held lightly in your
ear, the other end swept along every seam and joint while the part under
test is pressurized — a leak is audible as a hiss well before it's large
enough to show on the water gauge, and this costs nothing beyond hose
already on hand for the hose-connections stage. Once the ear-tube method
narrows the search to a general area, a soap-bubble solution (roughly one
part dish soap to four parts water, a spoonful of glycerin or corn syrup
for sturdier bubbles) brushed along that specific seam pinpoints the
exact spot visually — a useful second method, not a replacement.

**Never submerge a bellows or reservoir in water to look for bubbles.**
This is a documented, explicitly discouraged practice: it damages wood
and leather and is unreliable regardless of material tier.

## Pressure and leak verification, staged correctly

Follow the staged order — feeders, then reservoir, then pressure box,
then lid, then hoses — never skip ahead:

1. Block every opening that stage doesn't yet connect to.
2. Pressurize, either by hand-working the bellows or from the test rig.
3. Time how long it holds. A published reference figure is "at least 5
   seconds" for a reservoir at rest; this project recommends a higher
   bar, since it targets lower pressure than a typical reference and thus
   has less margin to begin with.
4. Find any leak with the ear-tube method, described above.

## Multi-note and chord verification

Once the pressure box and at least a few pipes exist:

1. Open several pipe valves or holes at once — simulate the densest
   chord the configured note list could actually produce — and confirm
   reservoir pressure doesn't visibly sag on the water-column gauge below
   the target.
2. If it sags, check hose bore first (the far more common, far cheaper
   cause), then reservoir volume or feeder-throw sizing, in that order.
   This test exists specifically to catch the real, documented failure —
   a 2024 build log reported exactly this ("I don't have enough air to
   play several pipes at once") — before final assembly, not after.

## Mechanical verification

The crankshaft, cranking wheel, pulleys, clutch, and connecting rods each
get a hand-turned, disconnected-from-the-next-stage test before being
connected to anything else — see *The Drivetrain* for the stroboscope/
marked-disc RPM check specifically. The general rule that governs every
mechanical stage in this book: **turn it by hand before you ever turn it
loaded, and turn it by hand before you ever add a motor.**
