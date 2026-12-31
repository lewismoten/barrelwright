# Research: precedents and history

Sources are listed in full in `sources.md`. This file distills what directly
shapes the design.

## The lineage we're building on

- **Carl Frei / Raffin / Stuber 20-note scale.** The de-facto standard scale for
  small hobbyist/busker crank organs since the mid-20th century. Most published
  hobby plans (Höffle, John Smith) target this note layout or a close variant,
  which is why we default to it (see `config/examples/20-note-cardboard.json`)
  while keeping the note list fully configurable.
- **The "John Smith" Basic 20-Note organ** (plans sold via Roll Cutter, built and
  documented by Paul Senger, COAA journal). This is the single most relevant
  precedent for "cheap, foolproof, buildable by an amateur or a school class":
  - Pipes are **flat-panel wood boxes**, not turned/tapered — four flat pieces
    glued into a rectangle, which avoids the hardest machining step in normal
    pipe-making (a tapered windway channel). We adopt this directly: our pipe
    generator produces 4 flat panels + a block foot + (for stopped pipes) a cap,
    nothing round or tapered.
  - **Cereal-box cardboard** is used as the windway spacer during construction —
    confirmation that cardboard is a legitimate structural material at this
    scale, not a toy substitute.
  - The roll/tracker is a **valve-free design**: the paper roll itself, pressed
    against a tracker bar, *is* the valve. No separate pouch/pallet valves to
    build or leak-test. We carry this principle into the "no complex valves"
    goal for the base kit; a motor+MIDI upgrade path can add real valves later.
  - Senger's build used ~160 unique wood pieces and took about 6 weeks part-time;
    "school children have built them in six weeks." That's the foolproof bar we
    are designing to.
  - Known failure points worth designing around: the pressure-box lid window
    glue (contact cement outperformed silicone sealant — use contact cement,
    not generic silicone, for any clear inspection window); bass-note tracker
    holes needed enlarging (4mm→6mm) on three of the lowest notes for enough air
    — our pipe-scale tool widens the foot/feed proportionally for the bottom
    octave rather than leaving it fixed.
- **Walter Höffle's 20-key organ (hobbydraaiorgel.nl, Dutch/German/English book).**
  Confirms the same 20-note Carl Frei/Raffin/Stuber scale and documents amateur
  substitutions that still worked: beech instead of fir for pipe wood (brighter
  tone), a soldering-iron-burned decoration technique in place of carving/
  painting, and PVC pipe + plywood/plexiglas discs for the take-up spool/winding
  reel in place of machined turned parts. His builder notes explicitly widened
  the tracker-bar hole spacing from 3.86mm to 5mm center-to-center to make
  drilling tolerant of hobby tools instead of needing precision equipment — the
  same "make the tolerance match the tool, not the historical spec" principle
  we apply throughout.
- **Laser-cut 20-note busker organ (Ian Dickinson, Nottinghack, EMF Camp 2018).**
  Proof this scale and layout digitizes cleanly to a laser cutter and that MIDI
  roll data converts straight to SVG for roll perforation — exactly the
  generated-files pipeline this repo wants (config → SVG/STL → cut/printed parts).
  His laser bed (1.2m) was narrower than a full roll, so he spliced sections —
  our roll/MIDI generator should split long rolls into cutter-bed-sized tiles by
  default rather than assuming one continuous strip.

## What we're changing vs. the classic plans

1. **Note count and note *selection* are both configurable**, not fixed at 20.
   Classic plans hard-code the Carl Frei scale; we parametrize pipe dimensions
   from acoustics (see `02-pipe-acoustics-and-scaling.md`) so any note list in a
   reasonable range produces a valid pipe set.
2. **Every part has at least a cardboard-and-tape path and a laser/3D-print
   path**, chosen per part, not per whole instrument — see
   `03-materials-matrix.md`. Classic plans assume one material throughout.
3. **Each build stage gets an explicit test jig**, so pipes can be tuned/voiced,
   and wind parts pressure-tested, before the whole organ exists — see
   `jigs/` and `04-tuning-and-verification.md`. The classic plans test everything
   assembled; waiting that long to find a leak is expensive in time.
4. **Pipes are designed to insert/remove without disturbing neighbors** — a
   recurring complaint in hobbyist build logs is those glued-in-place pipe racks
   that make re-tuning or swapping a cracked pipe a destructive operation. We
   use a notched rack + friction-fit foot (detailed in
   `docs/design/02-build-stages.md`, pipe-rack stage) specifically to fix this.

## Related mechanisms we're drawing on (not organ-specific)

- **Church/chamber pipe organs**: same flue-pipe acoustics and the same
  weighted/sprung-reservoir wind-regulation principle, just bigger. Their
  documented pipe-scale tables (mouth width as a fraction of circumference,
  cut-up as a fraction of mouth width) are the basis for our scaling formula —
  see `02-pipe-acoustics-and-scaling.md`.
- **Self-playing/automatic organs (fairground organs, orchestrions)**: the
  "declared program, mechanically read" pattern (pinned barrel, punched book,
  or paper roll) is the same pattern as our roll/MIDI-pneumatic upgrade path —
  we're keeping the *base* kit barrel/crank-driven rather than roll-driven to
  minimize part count, with the roll/tracker as a later optional stage, same as
  a "MIDI playback/controller" upgrade.
- **Cuckoo clocks and other bellows-driven mechanical sound**: tiny
  cuckoo-clock bellows (two small wedge bellows pumped by the clock movement,
  feeding two small flue whistles tuned a third apart) are the clearest
  existing proof that a *hand-sized*, low-pressure, low-flow bellows can
  reliably sound a tuned flue pipe — useful confirmation that our compact,
  chest-strap-sized bellows target (see `03-wind-system-bellows-reservoir.md`)
  is physically realistic, not just a hope.
- **The register/stop-pull idea** (a hand-pulled stop that changes which ranks
  of pipes sound, familiar from church organs) is noted as a *future* feature
  in `docs/design/02-build-stages.md` — it adds a sliding wind-chest layer we
  are deliberately deferring out of the fool-proof base kit.
