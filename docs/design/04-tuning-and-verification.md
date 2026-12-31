# Tuning and verification

## Principle: isolate before you integrate

Per the documented failure history (`docs/research/05-known-failure-modes-
and-lessons.md`), the single biggest cause of undiagnosable problems in this
instrument family is testing everything assembled at once. Every stage in
`02-build-stages.md` has its own isolated test for exactly this reason. Don't
skip a stage's test because "I'll catch it at final assembly" — by then you
can't tell which of 5 possible causes produced one symptom.

## Pitch verification (pipes)

1. Compute the expected frequency for the pipe's assigned note
   (`tools/pipe_scale` prints this in `pipes.json`).
2. Mount the pipe in `jigs/tuning-jig.md`, feed it constant air at the
   config's target pressure (real reservoir if built, otherwise
   `jigs/test-pressure-rig.md`'s manual-bulb or balloon-reservoir substitute).
3. Compare against a reference pitch — a phone tuner app, a cheap electronic
   tuner, or (zero-cost option) another already-tuned instrument/tuning fork.
4. Trim length in small increments (never retune by ear + memory alone; cut
   a little, retest, repeat) until in tune, then seal the cut end.
5. **Smoothness check across the rank**: once several pipes in a row are
   tuned and voiced, lay them in note order and sight down the cut-up line
   (or plot cut-up vs. note in a spreadsheet). It should curve smoothly. A
   visible jump flags a specific pipe to recheck — this is the direct,
   non-proprietary version of the "cut-up should increase totally uniformly"
   QA heuristic documented in the research notes.

## Pressure/leak verification (wind system)

Follow the staged order from `02-build-stages.md` (feeders → reservoir →
pressure box → lid → hoses), never skip ahead. At each stage:

1. Block every opening that stage doesn't yet connect to.
2. Pressurize (hand-work the bellows, or feed from
   `jigs/test-pressure-rig.md`).
3. Time how long it holds (reservoir: should hold "a slow count of 10" at
   minimum before measurably dropping — the published reference is "at least
   5 seconds," we recommend a higher bar since this kit targets lower
   pressure and thus has less margin).
4. **Find any leak with the ear-tube method**: a ~30cm length of flexible
   tubing (fish-tank airline is fine), one end at your ear, sweep the other
   end along every seam and joint. A leak is audible as a hiss well before
   it's large enough to measure on a gauge. Documented explicitly as the
   primary diagnostic tool because it's free (reuses hose you already have
   for the hose-connections stage) and reliable.
5. **Never submerge a bellows/reservoir in water to find bubbles** — this is
   a documented bad practice (damages wood/leather, unreliable) specifically
   called out to avoid in the research notes.

## Multi-note / chord verification

Once the pressure box and at least a few pipes are built:

1. Open several pipe valves/holes at once (simulate the densest chord the
   `notes` config could produce) and confirm the reservoir pressure doesn't
   visibly sag on the water-column gauge below the config's target.
2. If it sags: check hose bore first (most common cause — see materials
   matrix bore notes), then reservoir volume/feeder throw sizing
   (`docs/research/03-wind-system-bellows-reservoir.md`), in that order,
   since bore mismatches are far more common and far cheaper to fix than a
   full reservoir resize.

## Mechanical verification (drive train)

Each of crankshaft, cranking wheel, pulleys, clutch, and connecting rods gets
a hand-turned, disconnected-from-the-next-stage test before being connected
— see each stage's entry in `02-build-stages.md`. The general rule: **turn it
by hand before you ever turn it loaded, and turn it by hand before you ever
add a motor.**
