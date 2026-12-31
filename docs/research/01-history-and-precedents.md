# Research: precedents and history

Sources are listed in full in `sources.md`, including the IP/attribution
policy at the top of that file — read it before extending this doc. In short:
this file records historical/journalistic commentary about existing designs
(what a magazine article or hobbyist's own build-log page said exists), not
dimensions, drawings, or cut lists copied from anyone's paid plans. Our own
pipe scale, cut lists, and part designs (`config/`, `tools/pipe_scale/`) are
derived independently from physics and from free academic/educational sources
listed in `02-pipe-acoustics-and-scaling.md` and `03-wind-system-bellows-
reservoir.md`, not from this history.

## Historical context

- **Carl Frei / Raffin / Stuber 20-note scale.** The de-facto standard note
  layout for small hobbyist/busker crank organs since the mid-20th century —
  a historical fact about the instrument family, independent of any specific
  plan set. We default our example config to a 20-note range for that reason
  (see `config/examples/20-note-cardboard.json`), while keeping the note list
  fully configurable — our own scaling math, not a copied scale table,
  determines every pipe's actual dimensions.
- **Commercial hobby organ plans exist in this space** (sold historically via
  outlets such as Roll Cutter, and in book form by individual builders) and
  have been reviewed/described in third-party hobbyist journals such as the
  Carousel Organ Association of America's (COAA) member publication. We note,
  as general historical/engineering facts reported in that kind of published
  commentary, that small hobby organs in this family have historically used
  flat-panel (non-tapered) wooden pipe construction, a valve-free paper-roll-
  as-tracker reading mechanism, and cardboard as a legitimate construction
  material at small scale. These are **general facts about a known approach**,
  not anything copied from a specific paid plan set, and we independently
  decided to use a flat-panel pipe shape and treat cardboard as a first-class
  material because they fit our own goals (buildable with scissors and tape,
  no tapered-channel machining) — see `02-pipe-acoustics-and-scaling.md` for
  how our pipe geometry is actually derived.
- **Laser-cut 20-note busker organ (Ian Dickinson, Nottinghack, EMF Camp
  2018).** A hobbyist's own published build log (not a sold plan set)
  describing digitizing a hobby organ design to a laser cutter and converting
  MIDI roll data to SVG for roll perforation — general confirmation that this
  instrument family digitizes cleanly to the config → generated-file pipeline
  this repo is built around, and that a laser bed narrower than a full roll
  is a known, solvable tiling problem.

## What this project is actually built from

1. **Note count and note selection are configurable**, driven by our own
   acoustics-based pipe scaling (`02-pipe-acoustics-and-scaling.md`), not a
   copied scale table — any note list in a reasonable range produces a valid
   pipe set from first principles.
2. **Every part has at least a cardboard-and-tape path and a laser/3D-print
   path**, chosen per part, not per whole instrument — see
   `03-materials-matrix.md`.
3. **Each build stage gets an explicit test jig**, so pipes can be tuned/
   voiced, and wind parts pressure-tested, before the whole organ exists — see
   `jigs/` and `04-tuning-and-verification.md`.
4. **Pipes are designed to insert/remove without disturbing neighbors** — our
   own response to a general, widely-known complaint about glued-in-place pipe
   racks making re-tuning or swapping a pipe destructive. We use a notched
   rack + friction-fit foot (detailed in `docs/design/02-build-stages.md`,
   pipe-rack stage), our own mechanical design, not copied from any plan set.

## Related mechanisms we're drawing on (general engineering knowledge, not organ-specific)

- **Church/chamber pipe organs**: same flue-pipe acoustics and the same
  weighted/sprung-reservoir wind-regulation principle, just bigger — documented
  in public educational/academic sources (not sold plans), which our scaling
  formula is actually derived from. See `02-pipe-acoustics-and-scaling.md`.
- **Self-playing/automatic organs (fairground organs, orchestrions)**: the
  general, long-public-domain "declared program, mechanically read" pattern
  (pinned barrel, punched book, or paper roll) is the same pattern as our
  roll/MIDI-pneumatic upgrade path — we're keeping the *base* kit barrel/
  crank-driven rather than roll-driven to minimize part count, with the
  roll/tracker as a later optional stage, same as a "MIDI playback/controller"
  upgrade. See `04-self-playing-organs-and-related-mechanisms.md`.
- **Cuckoo clocks and other bellows-driven mechanical sound**: well-known,
  long-public mechanism (two small wedge bellows pumped by a clock movement,
  feeding small flue whistles) used here only as a scale-sanity check — proof
  that a hand-sized, low-pressure bellows can reliably sound a tuned flue pipe,
  supporting our compact, chest-strap-sized bellows target
  (`03-wind-system-bellows-reservoir.md`).
- **The register/stop-pull idea** (a hand-pulled stop that changes which ranks
  of pipes sound, standard and long-public-domain in church organ design) is
  noted as a *future* feature in `docs/design/02-build-stages.md` — a sliding
  wind-chest layer deliberately deferred out of the fool-proof base kit.
