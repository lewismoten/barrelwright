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
| Reservoir hold-time | Hardware tier, feeding into the reservoir's inlet with the real feeders disconnected |
| Pressure box leak test | Hardware tier, all pipe-feed holes taped shut |
| Multi-note chord sag test | Hardware tier only — the trash tier isn't steady enough to trust a sag reading |
