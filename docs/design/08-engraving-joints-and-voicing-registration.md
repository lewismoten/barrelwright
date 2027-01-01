# Engraving, joint style, and making the lip/windway hard to get wrong

Three different asks, tied together by the same goal: reduce the number of
things a builder has to get right by eye. Credits where due — Lewis also
flagged a real problem with the pipe generator's current output ("currently
showing solid boxes" instead of a cut/engrave line drawing); that's a bug in
`viewer/svg_export.js`/`tools/pipe_scale/svg_export.py` to fix alongside
this, tracked in `docs/progress.md`.

## Engraving scheme

Four distinct engraved layers, each solving a different problem:

1. **Bottom of the pipe (the foot, the end a builder actually looks at
   while sorting pipes in a rack)**: note letter + octave, using **dot
   notation above/below the letter** rather than spelling out an octave
   number — e.g. a dot above `C` for one octave up from a reference octave,
   two dots for two octaves up, a dot below for one octave down. This is
   not invented for this project: it's the historical **Helmholtz pitch
   notation** convention (c, c′, c″ in print; a raised dot in engraving/
   engraved instrument scale marking serves the same role as the prime
   mark when cutting rather than typesetting) — a real, citable, public-
   domain notational standard, not a custom scheme. Sharps marked with the
   usual `#`.
2. **Front of the pipe (visible in the case)**: an optional decorative
   flourish/accent — purely cosmetic, a simple repeatable engraved pattern
   scaled to the pipe's own width, off by default. This is the one purely
   aesthetic item on this list and should be treated as lowest priority
   relative to the other three.
3. **Back of the pipe (never visible once installed)**: the pipe's full,
   unambiguous identification — note name, MIDI number, frequency, open/
   stopped — exactly the fields already in `pipes.json`. This is a
   service/reference label, not a design element, so it can be as verbose
   as it's useful to be.
4. **Inside mating edges (visible only during assembly, never after)**:
   matching index marks on every pair of edges that glue/join together —
   e.g. the front panel's left edge and the left-side panel's front edge
   both get a small engraved "A", the next joint pair both get "B," and so
   on around the pipe. This directly answers the "I got confused about
   parts location" problem: instead of inferring which edge goes where
   from the overall shape, every joint is labeled on both sides it joins,
   and the marks sit on the inside face specifically so they disappear
   once assembled. Laser box-generator tools in wide use already do exactly
   this (panel names/letters placed on a non-visible face) — adopting the
   same convention, not inventing a new one.

## Joint style: straight cut vs finger joint ("castle wall" tabs)

Both should be selectable per build, same pattern as material tier:

- **Straight (butt) cut**: the simplest possible panel edge, glued flat
  against its neighbor. Lowest skill/tool requirement, works identically
  on a laser, a hand-cut cardboard template, or a vinyl cutter. No self-
  alignment — the builder has to hold panels square while the glue sets,
  which is where the inside-edge index marks above do the most good.
- **Finger joint (the interlocking rectangular-tab pattern used by
  standard laser box generators, sometimes described as looking like
  castle battlements)**: stronger, glue-optional for a snug fit, and
  **self-aligning** — a finger only fits its matching slot one way, which
  independently solves a chunk of the "which part goes where" confusion
  without even needing the index marks (though we keep both, since finger
  joints still don't tell you *which* panel pair they belong to on a
  12-panel pipe+case assembly). Finger count and width are derived from
  the panel's own edge length and the configured material thickness
  (number of fingers = odd, so both ends of an edge match, per the
  standard rule used by every laser box generator we reviewed), with kerf
  compensation applied the same way those tools do: tabs grow by kerf/2
  per shoulder, slots shrink by kerf/2 per shoulder, so the beam's own
  material removal makes them match. Only meaningful for the makerspace
  (laser-cut) tier — hand-cutting precise finger joints from cardboard
  with scissors is realistically harder than a butt joint, not easier, so
  the trash/hardware tiers default to straight cuts regardless of this
  setting.

## The lip/windway: making it hard to get wrong, not just documented well

This is the single most voicing-sensitive part of the whole instrument
(`docs/research/02-pipe-acoustics-and-scaling.md`), and the honest answer
to "how can a laser cutter or 3D printer help with this" is: **not by
cutting the part more precisely alone — precision was never really the
failure mode. The failure mode is a human aligning two separate, freely-
movable edges by eye.** The fix is to replace "align it by eye" with
"it physically cannot go in misaligned," using features a laser or printer
can produce but a hand saw can't:

1. **A registered rabbet/step for the languid, not a free edge.** Instead
   of gluing a flat languid piece against the foot block and hoping its
   front edge sits parallel to the lower lip at the right depth, cut (or
   print) a **stepped shelf** into the foot block sized exactly to the
   languid's own thickness — the languid can only seat flush at one depth
   and one angle, because the step itself defines both. This turns the two
   hardest-to-judge-by-eye dimensions (windway gap and languid parallelism)
   into "does the part physically sit flush in its slot," which is easy
   to verify visually and impossible to get subtly wrong the way a
   freehand glue-up is.
2. **A dedicated, exact-thickness windway-gap shim as its own generated
   part**, instead of a scrap of cardboard eyeballed to "about right" (the
   traditional, documented-as-finicky method). The shim's thickness comes
   directly from `scale.py`'s computed windway gap for that note, and its
   own material thickness is a config value — at the trash tier this is
   still cut from cardboard, but cut to an exact computed size by the same
   generator that sizes everything else, not guessed.
3. **3D printing can go one step further and remove the assembly step
   entirely**: print the foot + windway + languid-register as a single
   part, with the windway gap already correct in the print, no separate
   languid insertion at all. This is the strongest argument for
   recommending a 3D-printed foot specifically — not because printing is
   more "precise" in the abstract, but because it eliminates an assembly
   step that is the actual source of error, not just a dimension that's
   hard to cut.
4. **Hose/tube alignment into the foot**: a laser-cut foot gets a hole cut
   to the pipe's own computed minimum feed bore (from `pipes.json`) with a
   friction-fit collar part generated at the same bore, rather than a
   hand-drilled hole of whatever size happened to be on hand — a mismatched
   bore is a documented real-world cause of a starved or turbulent pipe
   (`docs/research/05-known-failure-modes-and-lessons.md`). A 3D-printed
   foot can go further still and print an integrated barbed nozzle *at a
   slight upward angle into the foot chamber*, rather than a perpendicular
   hole — aiming the incoming air stream away from a head-on impact with
   the chamber wall (a documented general source of turbulence noise in
   small wind chests) and toward a smoother path up into the windway. This
   is our own engineering judgment about chamber geometry, not a measured
   or sourced angle — flag it the same way the bend-shortening formula in
   `07-bent-pipes-compact-footprint.md` is flagged, as a reasonable design
   choice to verify by ear on the tuning jig, not a guaranteed-correct
   number.

## Nicking — a real voicing technique this project doesn't implement yet

Historical sources (John W. Hinton, *Practical Organ-Building*, 1881 —
`docs/research/09-historical-organ-building-literature.md` §1) describe
**nicking**: a row of small sawtooth notches cut into the languid's
straight edge (metal pipes) or the block's upper edge (wooden pipes),
which smooths the wind sheet as it leaves the windway and meets the upper
lip. Too little nicking and an unvoiced pipe "chirp[s] or whistle[s]
before its note"; too much and you get "a huskiness or buzzing." Listed
there alongside scale, mouth height, foot-hole diameter, windway width,
and wind pressure as one of six factors period voicers treated as
load-bearing for tone — our generator currently computes the other five
per pipe but has no nicking feature at all (no notch geometry on the
languid-register rabbet or the windway shim). **Not implemented this
session** — flagged here as a real, citable gap, and a plausible future
addition to the languid-register rabbet (a row of small notches along its
leading edge) once there's a physical pipe to voice-test the effect on.

## Languid thickness — a derivable rule we currently hard-code

The same source gives a concrete ratio: a languid's front-edge thickness
should be about 1/4 of the mouth's own cut-up height (`09-historical-...
md` §2). Today, `languid_thickness_mm` (`ScaleConfig`) is a single flat
default (1.5mm) applied to every pipe in the rank regardless of its size.
A future revision could derive it per-pipe from that pipe's own computed
cut-up instead — flagged as a concrete, sourced improvement, not yet
implemented (no test coverage change made this session).

None of this replaces the actual tuning/voicing procedure in
`docs/design/04-tuning-and-verification.md` — a pipe built with every one
of these registration features still needs to be tuned and voiced on the
jig. What it removes is the chance of a *silent* assembly mistake (a
languid seated at the wrong depth, a hose feeding the wrong bore) that
would otherwise only show up as "this pipe won't speak" with no obvious
cause, which is exactly the kind of failure the research notes
(`docs/research/05-known-failure-modes-and-lessons.md`) describe repeatedly.

## What this changes in the generator (tracked in `docs/progress.md`)

- Fix: the SVG generator (`tools/pipe_scale/svg_export.py` and
  `viewer/svg_export.js`) currently emits filled/solid rectangles; it needs
  to emit outline-only cut paths (red stroke, no fill) with engrave layers
  as separate-colored strokes, matching the laser-workflow convention
  already described in `docs/design/02-build-stages.md`'s generated-file
  pipeline.
- New: the four engraving layers above, as toggleable generator options.
- New: finger-joint tab geometry as an alternative to the current plain
  rectangular panel outlines, selectable per build, makerspace-tier only.
- New: the languid-register step, dedicated windway shim part, and hose-
  collar/nozzle geometry, all computed from each pipe's own `pipes.json`
  values.
