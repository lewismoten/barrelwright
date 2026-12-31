# Constant-pressure test rig

Supplies steady, known-pressure air before the bellows and reservoir exist
(or to isolate a stage's test from a half-built wind system), and doubles as
the leak-isolation and measurement tool for every "pressure box" style test
in `docs/design/02-build-stages.md` and `04-tuning-and-verification.md`.

## Two tiers

### Trash/thrift tier: hand bulb or balloon reservoir
- A turkey-baster bulb, a bicycle hand pump with the check valve removed, or
  a thrift-store blood-pressure cuff bulb, feeding a small inline reservoir
  (a party balloon or a juice carton with a weighted flap, per the materials
  matrix's reservoir-flap entry) to smooth the pulses into something close to
  steady.
- Good enough for single-pipe tuning and small leak checks; not steady enough
  for multi-note chord verification — use the hardware tier for that.

### Hardware tier: aquarium air pump + a small surge tank
- A cheap aquarium air pump (the same family of hardware as the fish-tank
  airline tubing this kit already uses) feeding a small sealed container
  (another juice carton, or a mason jar with a two-hole lid) as a surge tank,
  then out through a needle valve or simply a length of thin tubing used as a
  deliberate flow restrictor to set pressure.
- Steady enough for reservoir hold-time tests and multi-note chord
  verification.

### Steadiest tier: a water-sealed bucket "gasometer" — the same principle as the ancient water organ

Two 5-gallon buckets (or a bucket inside a slightly larger tub), one
upside-down and partly submerged in the other's water: this is a miniature
**gasometer** — a water-sealed floating bell, the same device city gas works
used for over a century to store gas at a steady pressure, and (more to the
point for this project) **the same working principle as the Hydraulis, the
ancient water organ described in Hero of Alexandria's *Pneumatics***: a
hand pump forces air under an inverted vessel standing in water; the
displaced water rises around it and its weight presses steadily on the
trapped air, which is what actually feeds the pipes a smooth supply between
pump strokes — not the pump directly. A modern hobbyist blog documents
building almost exactly this to pressure-test a toy pipe organ: a bucket
pushed down into a tub of water to trap air, a valve and hose straight to
the organ, and "the little pipe organ made a lovely whistling noise" on the
first try — good independent confirmation this works at our exact scale and
pressure, not just at gasometer-industrial scale.

**Why this is worth building instead of just using the aquarium-pump tier**:
- **Pressure is set purely by weight ÷ area**, exactly the same formula
  already used for a weighted reservoir top in
  `docs/research/03-wind-system-bellows-reservoir.md` (`W ≈ 5.2 × A × P`) —
  add or remove weight on the floating bucket (rocks, water bottles) to dial
  in an exact target pressure, with no valve or pump speed to fuss over.
- **It genuinely cannot overshoot pressure** the way a pump-fed surge tank
  can if a restrictor is misjudged — the floating bucket simply can't push
  harder than its own weight allows, which matters when pressure-testing a
  cardboard-tier pressure box that has much less margin before it leaks or
  deforms than a plywood one.
- **It needs no pump at all for a single short test** — push the bucket down
  by hand to trap and compress the air, open the valve, and you have a
  steady-pressure air supply for as long as the bucket takes to fully rise
  back up. For longer or repeated testing without re-pushing by hand, a
  forum discussion of the same "water bellows" principle for a blacksmith's
  forge describes running two such buckets in tandem (one sinking while the
  other rises, linked by a lever or pulley) for continuous supply — worth
  doing only if a single stage's test genuinely needs sustained duration,
  not for a quick leak check.
- **A completely hands-free, continuously self-refilling version exists**
  too, again documented by the same hobbyist pipe-organ test: a length of
  tubing with small holes, run through a stream of falling water (a
  **trompe** — entraining air into falling water via Bernoulli's principle,
  the same idea that powers old hydraulic air compressors), feeding air
  automatically into the submerged bucket without any hand pump at all. This
  is a fun, genuinely free-standing-fountain-powered option, not something
  to build before the simpler push-the-bucket-by-hand version proves the
  rest of the rig works — treat it as an optional upgrade, not the default.

**How fast it "drains" (discharges) and why that matters**: the rate air
escapes from the bucket as you draw it down depends on the outlet hose's
bore relative to how fast the pipe(s) under test consume air — too narrow a
hose and the trapped air empties slower than the pipes want it (the pipe
sounds starved even though the bucket has plenty of air left); too wide and
a short test uses up the trapped air faster than expected. Size the test
rig's hose at least as generously as the bore table in
`03-materials-matrix.md`'s air-tightness notes for whatever pipe you're
testing, not smaller "to be safe."

## Required: a water-column pressure gauge (build this regardless of tier)

A clear length of tubing (fish-tank airline is fine) taped vertically to a
ruler, bent into a U, half-filled with water (add a drop of food coloring to
see it clearly), with one end connected into the air path via a T-fitting.
The height difference between the two water columns, in mm, **is** the
pressure in mm water column — the exact unit every wind-system calculation
in this project uses (`docs/research/03-wind-system-bellows-reservoir.md`).
This is the cheapest accurate pressure gauge possible and needs no
calibration; build one before testing any wind-carrying stage.

## Leak-finding: the ear-tube method

A ~30cm length of flexible tubing, one end held lightly in your ear, the
other end swept along every seam, joint, and glued edge while the part under
test is pressurized. A leak sounds like a hiss, audible well before it would
show on the water gauge. This is the documented, zero-additional-cost
diagnostic method from `docs/research/05-known-failure-modes-and-lessons.md`
— reuse a hose scrap, don't buy or build anything dedicated for it.

**Do not** submerge any wind-carrying part in water to look for bubbles —
documented as damaging to wood/leather and unreliable regardless of material
tier.

## Using this rig per stage

| Stage under test | Rig mode |
|---|---|
| Pipe tuning | Trash tier is sufficient; connect via the tuning jig |
| Feeder (bellows) isolation | Either tier, blocked outlet, hand-work the bellows itself — the rig isn't even needed here, the bellows is its own pressure source for this one test |
| Reservoir hold-time | Hardware or bucket-gasometer tier, feeding into the reservoir's inlet with the real feeders disconnected |
| Pressure box leak test | Hardware or bucket-gasometer tier, all pipe-feed holes taped shut |
| Multi-note chord sag test | Bucket-gasometer tier preferred (steadiest, won't overshoot), hardware tier acceptable — the trash tier isn't steady enough to trust a sag reading |
