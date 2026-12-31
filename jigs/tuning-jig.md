# Tuning jig

Holds one pipe upright, fed with constant air, so you can tune it before the
pipe rack, bellows, or case exist — and re-tune it later without pulling
anything else apart.

## What it needs to do

1. Hold the pipe foot firmly but removably (friction-fit, same principle as
   the pipe rack in `docs/design/02-build-stages.md`).
2. Accept air from either a real pressure-box feed hose, or
   `test-pressure-rig.md`'s standalone constant-pressure source, through the
   same bore/connector the final hose-connections stage will use — so
   tuning happens at the same pressure the pipe will actually see in use,
   not an arbitrary test pressure.
3. Hold the pipe vertical and accessible for **turning the tuning
   leadscrew** (both pipe types, per `docs/design/06-pipe-tuning-mechanisms.md`)
   between test blows — not for tapping or sliding a friction part.

## Build (any material tier)

- **Base**: a flat board (any `03-materials-matrix.md` panel material) with
  a hole or notch sized to the pipe foot's bore, matching the foot-locating
  pin/notch design used in the pipe rack so the jig and the final rack behave
  the same way.
- **Air inlet**: a short length of the same hose/tubing used in the
  hose-connections stage, so bore effects are consistent between jig-tuning
  and final installation.
- **Mounting**: a scrap-wood or cardboard-tube stand, or simply clamp the
  board to a table edge — this part has essentially no tolerance requirement.

## Procedure

See `docs/design/04-tuning-and-verification.md`'s pitch-verification section
for the actual tuning steps. This jig exists purely to let you repeat "blow
it, check pitch, turn the leadscrew a bit, repeat" without the rest of the
organ present.

**Turning the screw, not tapping or sliding**: per
`docs/design/06-pipe-tuning-mechanisms.md`, every tier of this kit uses a
captive leadscrew (bolt/wing-nut, threaded dowel, or a 3D-printed
leadscrew nut/carriage — see `03-materials-matrix.md`'s "tuning mechanism"
row) through a fixed nut/block to move the stopper (stopped pipes) or
slide cover (open pipes). Before first voicing, turn the screw through its
full travel by hand to confirm it moves freely with no binding — a screw
that's hard to turn under air pressure invites the exact "how hard do I
force this" judgment call this mechanism was chosen to avoid. Only the
trash-tier friction-only fallback (no screw) is tapped/seated by hand, and
only because it has no screw to turn; expect it to drift sharp over time
and re-check more often, per `06-pipe-tuning-mechanisms.md`.

## Known-critical dimensions while trimming (from documented experience)

Per `docs/research/05-known-failure-modes-and-lessons.md`, two dimensions are
genuinely voicing-sensitive and worth double-checking by gauge every time you
trim, rather than trusting the computed starting value alone:

- **Windway gap** (the air-slit width at the foot) — check with a thin
  cardboard shim cut to the config's target gap; if it's not consistent
  along the whole slit width, the pipe will speak unevenly or not at all.
- **Mouth cut-up** — small changes here affect both pitch and tone
  noticeably more than changes to the body length below the mouth do, which
  is why `tools/pipe_scale` computes cut-up from mouth width rather than
  leaving it as an independent guess.
