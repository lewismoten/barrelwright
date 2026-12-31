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
3. Hold the pipe vertical and accessible for trimming the open end (open
   pipes) or adjusting the cap position (stopped pipes) between test blows.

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
it, check pitch, trim a little, repeat" without the rest of the organ
present.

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
