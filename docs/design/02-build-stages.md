# Build stages

Each stage below can be built independently (so multiple people can work in
parallel) and has its own test jig/verification step — see
`04-tuning-and-verification.md` and `jigs/` for the jigs themselves. Stages
are listed in a sensible build order, but the only hard dependency chain is:
**pipes + pressure box + bellows + reservoir must each pass their own test
before final assembly**, because the research notes
(`docs/research/05-known-failure-modes-and-lessons.md`) show that's exactly
where undiagnosable compound failures come from.

For material options per stage, see `03-materials-matrix.md`. "Generated
file" below means `tools/pipe_scale` (pipes today; other stages' generators
are tracked in `docs/progress.md` as not yet built).

**Recommended validation-first order (added, doesn't change the stage list
below)**: before starting stage 1 "for real," cut and voice one or two
throwaway pipes — or a small handful spanning the pitch range for more
confidence — fed by mouth or a simple improvised hand bellows/the
pressure-test rig, and confirm they speak promptly and hold pitch. Multiple
independent builder accounts converge on this as the highest-value early
validation step, since pipe voicing is both the hardest, most by-ear skill in
the whole project and the cheapest single part to get wrong and redo — see
`docs/research/07-builder-success-factors.md` section 5 for the full
reasoning and sources. This is a zero-commitment pass, not a new permanent
stage; the real stage-1 pipe build (below) still happens first among the
permanent stages, same as before.

## 1. Pipes
Flat-panel rectangular boxes (4 side panels + foot block + cap for stopped
pipes), dimensions from `tools/pipe_scale/scale.py`. Built and voiced
**before** the pipe rack, bellows, or anything else — a pipe is the cheapest,
fastest thing to get wrong and redo, so get it right in isolation first.

**Tuning mechanism**: per `docs/design/06-pipe-tuning-mechanisms.md`, tuning
is a **captive leadscrew**, not tapping or friction-sliding a part. A stopped
pipe's stopper block rides a central threaded rod through a fixed nut;
turning the rod moves the stopper in (sharper) or out (flatter), with the
leather/felt wrap doing the air seal only — never the holding. An open pipe
gets a sliding cover plate over a slot near the top of the front panel, on
the same leadscrew principle, turning a screw to lengthen or shorten the
effective top opening. See `03-materials-matrix.md`'s "tuning mechanism" row
for the hardware at each tier; the trash-tier friction-only fallback is
still documented there, with its known sharpening-drift direction, for
builders who skip the screw.
**Test jig**: `jigs/tuning-jig.md` — holds one pipe upright, feeds it from the
pressure-test rig (`jigs/test-pressure-rig.md`) if the bellows don't exist
yet, gives a reference pitch to tune against, and exercises the leadscrew
through its full travel before first voicing.

## 2. Pipe rack
A notched rail (one notch per note, spaced from the same `notes` config
value the tracker/valve layout uses) that holds each pipe by friction/gravity
at its foot, **not glued** — so any single pipe lifts straight out for
tuning, inspection, or replacement without touching its neighbors. This
directly answers the brief's "easy way to add/remove [pipes]" requirement and
the research notes' observation that glued-in pipe racks are a common,
avoidable source of destructive repairs.
**Test**: dry-fit every pipe in its slot, confirm none touch, confirm each
lifts out one-handed.

## 3. Bellows (feeders)
Hinged wedge bellows, crank-driven, built and leak-tested as a pair in
isolation before being connected to anything else — per the staged-isolation
testing procedure in the research notes.
**Test jig**: `jigs/test-pressure-rig.md`'s feeder-isolation mode — block the
outlet, work the bellows by hand, confirm it holds air and the valve doesn't
hiss.

## 4. Reservoir
Receives pulsed air from the feeders, smooths it, and sets final pressure via
a sprung (default) or weighted top — see
`docs/research/03-wind-system-bellows-reservoir.md` for the sizing math.
Includes a required spring-loaded relief/spill valve.
**Test**: connect to the (already-tested) bellows only, confirm the reservoir
rises and holds for the target number of seconds at the target pressure
(water-column gauge from `jigs/test-pressure-rig.md`), confirm the relief
valve trips before over-pressure.

## 5. Pressure box
The central air-distribution box: receives wind from the reservoir, holds the
valve/tracker mechanism, and feeds each pipe's hose connection.
**Test**: seal all pipe-feed holes with tape, confirm it holds pressure with
no measurable effect on bellows-cranking effort (same test the research notes
describe for the real organ).

## 6. Pressure box lid
Removable, with a clear inspection window. Window seal uses contact cement
(not silicone — see research notes item 3 in the John Smith lessons file),
window itself from any clear thrift/trash material (`03-materials-matrix.md`).
A fully clear (acrylic/glass) pressure box, not just a windowed lid, is a
supported build option in its own right — see
`docs/design/05-program-readers-and-roll-options.md`'s "clear pressure box"
section.
**Test**: lid on, repeat the pressure-box leak test; confirm the lid gasket
is mechanically retained (screwed/friction-channel), not glued, so it can be
replaced later without adhesive residue.

## 7. Hose connections
Per-pipe feed hose from the pressure box to each pipe's foot, bore sized per
note from `pipes.json`'s computed minimum bore (see
`03-materials-matrix.md`'s air-tightness notes).
**Test**: with the pressure box pressurized (from the tested bellows+
reservoir, or the test rig), confirm each hose outlet alone gives a steady
hiss of the expected rough volume — an unusually weak or strong hiss on one
hose flags a bore mismatch or a kink before any pipe is attached.

## 8. Crankshaft
Converts hand (or motor) rotation into the feeders' reciprocating motion.
**Design check, not just a build check**: crank throw/radius must leave
clearance to the pressure box — compute this from the configured crank
geometry rather than assuming a fixed gap (research notes item 4: this
exact clearance mistake is the single most-repeated complaint about the
reference design).
**Test**: turn by hand through a full rotation with the bellows disconnected,
confirm no part of the crank path touches the pressure box or case at any
point in the rotation.

## 9. Cranking wheel / handle
The hand-turned input. A simple wooden-spoke wheel or offset handle; the
clutch mechanism (below) sits between this and the crankshaft so the handle
can be disengaged without removing it.
**Test**: turn under no load, confirm smooth rotation with no binding.

## 10. Pulleys and drive discs
Transmit rotation from the cranking wheel to the crankshaft (and, in a
roll/barrel-driven base kit, to the barrel or roll take-up spool). Ratio is a
config value so a builder can trade cranking effort against tempo stability.
**Test**: with the belt/cord installed but the crankshaft disconnected,
confirm no slippage under hand-cranking at the target speed.

## 11. Clutch mechanism
A simple push/pull detent (notched disc + spring-loaded pin, per
`03-materials-matrix.md`) that disengages the drive train from the
barrel/roll mechanism — needed for rewinding a roll or swapping a barrel
without un-cranking the whole drive train backward.
**Test**: engage/disengage by hand at least 10 times, confirm it holds firmly
engaged under normal cranking load and releases cleanly.

## 12. Connecting rods
Link the crankshaft to each feeder. Pivots use mechanically-retained
bushings/gaskets, not glued joints, for the same serviceability reason as the
pressure-box lid.
**Test**: full-rotation hand test with bellows attached, confirm each feeder
gets equal, full-stroke travel (per the "all feeders should feel the same
effort" check in the research notes).

## 13. Base and wood panels (case)
The case structure holding every other stage together. Layout (pipe bay
width, pressure-box bay, crank-side clearance) is computed from the actual
pipe-width table and crankshaft geometry the config produces — never a fixed
assumed size, which is how the reference design's "bass pipes don't fit"
problem happened (research notes item 6).
**Test**: dry-fit every other completed stage into the case before any
permanent fastening.

## 14. Straps / cart mount
Chest-strap attachment points or a small-cart mounting plate, sized against
the config's target total weight. A chest-worn build and a cart-mounted build
share every other stage; only this stage differs.
**Test**: fully loaded weight-bearing test on the actual strap/mount hardware
before trusting it in use.

## 15. Motor mount (optional)
Bolts a small gear-motor to the crankshaft/pulley system in place of hand
cranking. Doesn't change the wind system; the bellows don't know whether
they're being driven by hand or motor.
**Test**: run at target RPM with the bellows disconnected first (same
no-binding check as the manual crank), then reconnect and re-run the
reservoir pressure-hold test, since a motor's steadier but potentially faster
cranking can change the reservoir's working point.

## 16. MIDI playback/controller (optional)
Swaps the barrel/roll program reader for a microcontroller + solenoid valve
manifold reading a MIDI file, per the "swappable program reader" design in
`docs/research/04-self-playing-organs-and-related-mechanisms.md`. Does not
touch the wind system, pipes, or case. Hardware options (Arduino/Pico +
shift registers, optional Raspberry Pi Zero for SD card/Bluetooth) are
detailed in `docs/design/05-program-readers-and-roll-options.md`.
**Test**: with pipes disconnected, confirm each solenoid fires on its correct
note and timing against a known test MIDI file before connecting pipes.

## Future stages (not in the base kit — see `00-overview-and-goals.md`)

- **Percussion** (xylophone, triangle, drum) — additional striker hardware
  reading extra channels from the same barrel/roll/MIDI program.
- **Conductor figure** — a cam-driven moving figure, same program-channel
  pattern as percussion.
- **Stop-pull rank selector** — a single slider in the pressure box that
  shuts off one group of pipes, independent of the wind supply or program.
