# Research: pipe acoustics and scaling (the math behind `tools/pipe_scale`)

## Pitch → sounding length

A flue pipe is, acoustically, a resonant air column driven by an edge tone at
the mouth. Two cases, both used in this kit:

- **Open pipe** (open at both the mouth end and the top): resonates with its
  fundamental when the sounding length is close to **half a wavelength**.
- **Stopped pipe** (capped at the top): resonates at a **quarter wavelength**,
  i.e. a stopped pipe sounds *one octave lower* than an open pipe of the same
  length — this is why bass notes in small organs are almost always stopped,
  to keep the instrument compact.

Real pipes speak slightly flat of the ideal column length because the moving
air "sees" a bit of extra length at each open end (the *end correction*). The
standard approximations, with `D` = internal width/diameter at the mouth:

```
open pipe:    L_sound = c / (2f) - 0.6 * D      (end correction at both ends)
stopped pipe: L_sound = c / (4f) - 0.3 * D      (end correction at the open end only)
```

where `c` = speed of sound (343,000 mm/s at ~20°C) and `f` = target frequency
in Hz (equal temperament: `f = 440 * 2^((midi-69)/12)`).

`tools/pipe_scale/scale.py` implements exactly this, with `D` taken from the
scale rule below, and then adds the mouth cut-up and foot/body allowance to get
a cuttable total length.

## Width scale (how fat each pipe is)

Organ-building sources agree on two conventions for recording pipe width and
disagree on which exact fraction to use, but they agree on the *shape* of the
rule: width shrinks by a fixed ratio each octave (a geometric "halving
number"), and mouth width is **a fraction of the pipe's own circumference at
the mouth** (commonly 1/4, with some ranks as narrow as 2/9 or as wide as
2/7 — see `sources.md`, Craftsman Pipe Organs' *Mouth Ratios and Taper
Fractions*). For square wooden pipes specifically, both the practical-building
sources and the 2023 Rucz et al. acoustics paper confirm **mouth width equals
the pipe's own internal width** (not a fraction of it) — the mouth is simply
as wide as the box.

Our rule, implemented in `scale.py`:

```
width(note) = base_width * 2 ^ (-(note - lowest_note) / halving_interval)
```

- `base_width` and `halving_interval` are config knobs (`config/schema`), not
  hard-coded, so a builder can make a "fatter, louder bass" or "all-thin,
  compact" instrument.
- Default `halving_interval = 10` semitones (slightly steeper than the
  classical 12-13 semitone "normal scale" used in church organs) because a
  hobby organ's pipe case is short on depth; steeper narrowing keeps the
  treble pipes from needing an impractically wide case while still giving bass
  pipes enough volume to speak reliably at modest pressure.
- Width is clamped to a configurable `[min_width, max_width]` (default
  10–70mm) — below ~10mm a flue mouth gets too fussy to voice by hand; above
  ~70mm a laser bed/hobby plywood sheet starts to struggle with single-piece
  panels.

Depth = width (square pipe cross-section), per the classic flat-panel designs;
this is the single biggest simplification vs. "real" organ pipes and is the
reason these pipes can be built from flat sheet stock with no tapering.

## Mouth cut-up

Cut-up (mouth height, lower lip to upper lip) is taken as **1/4 of the mouth
width**, the low-to-mid end of the 1/4–1/3 range organ-building references
give for "normal" voicing. A lower cut-up (closer to 1/5) speaks more readily
at low pressure but is quieter and slower to start — appropriate for a hand-
cranked instrument with a modest bellows, which is why we default toward the
low end rather than the louder, higher-pressure end of the range.

## Putting it together: total cut length

```
total_length = sounding_length           (from the pitch formula above)
              + cut_up                   (material removed below the mouth for the lip)
              + foot_allowance            (the block foot below the mouth, config: default 25mm)
              + (stopped ? cap_overlap : 0)   (extra length so the cap/stopper has something to grip)
              + voicing_margin            (default +8%, trimmable at tuning time — see jigs/tuning-jig.md)
```

The **voicing margin** matters more than it looks: theoretical sounding length
always speaks slightly flat in practice (glue-joint thickness, voicing quirks,
the actual air density on build day), which is why pipe makers in general cut
a flue pipe a bit long and trim it to pitch at assembly rather than cutting to
the exact calculated length. `scale.py` bakes in a conservative default margin
(+8%, configurable) for exactly that reason, and the tuning jig
(`jigs/tuning-jig.md`) is specifically a cut-to-pitch fixture, not just a
"does it make a sound" check.

## Open vs. stopped: the split point

Config key `stop_below_midi` (default: bottom 7 of 20 notes, i.e. notes below
roughly D3 in the Carl Frei layout) marks which notes are built stopped. Below
that split, stopped construction keeps pipe length under ~500mm, which still
fits a chest-strapped case; above it, open pipes are simpler to build (no cap)
and give the brighter treble tone buskers expect. This split is a config value,
not a hard-coded cutoff, so a build with a deeper bass range can push more
notes into the stopped range.
