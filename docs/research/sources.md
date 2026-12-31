# Sources

Research pulled via web search/extract on 2026-12-31. Quoted facts and figures
in `docs/research/*.md` trace back to these.

## Barrel/crank organ precedents
- Joel Shprentz, "Laser Cut 20-Note Busker Organ," *Mechanical Music Digest*,
  2018-09-07 — Ian Dickinson's digitized plans, laser-cut at Nottinghack,
  MIDI→SVG roll conversion. https://www.mmdigest.com/archives/Digests/201809/2018.09.07.01.html
- Paul Senger, "Building the John Smith Organ," *Carousel Organ Association of
  America* journal (COAA), issues 24–25. Primary source for the Basic 20-Note
  design: flat-panel pipes, cardboard windway spacer, valve-free roll/tracker,
  known failure points (lid window glue, bass tracker hole size).
  https://coaa.us/index_archive/Issues_21_to_30/Building%20the%20John%20Smith%20Organ_Paul%20Senger,%20_24%20&%2025.pdf
- Walter Höffle, 20-key crank organ plans and construction report, via
  hobbydraaiorgel.nl (Hobbycrankorgan). Carl Frei/Raffin/Stuber scale reference,
  amateur material substitutions (beech vs fir, PVC spool, burned decoration).
  http://www.hobbydraaiorgel.nl/subdir/en_hoeffle.htm ,
  http://www.hobbydraaiorgel.nl/subdir/en_bouwhoeffle.htm

## Pipe acoustics and scaling
- "Mouth Ratios and Taper Fractions," Craftsman Pipe Organs.
  https://www.craftsmanpipeorgans.com/documenting-pipe-organs/pipe-documentation/pipe-scale-notation-mouth-and-taper/
- J. Rucz et al., "An Improved Scaling Method for Wooden Flue Organ Pipes,"
  Forum Acusticum 2023. Confirms mouth width = internal pipe width for wood
  pipes; experimental scaling series data.
  https://dael.euracoustics.org/confs/fa2023/data/articles/000917.pdf
- Pasi Organs, flue pipe scale tables (diameter/cut-up/mouth-width by rank).
  https://www.pasiorgans.com/pdfs/flue.pdf
- fonema.liljencrantz.se, pipe scaling data (halving-number / "skinniness"
  terminology reference). https://fonema.liljencrantz.se/violpip/pipescaledata.html

## Wind systems (bellows / reservoir / pressure)
- "Pipe-Organ Reservoirs, Regulators, and Schwimmers Explained," Craftsman Pipe
  Organs — weighted-top static pressure formula (W ≈ 5.2·A·P).
  https://www.craftsmanpipeorgans.com/how-a-pipe-organ-works/wind-system/reservoirs-regulators-schwimmers-explained
- Quadrivium EnsembleBot, "PipeWind – Organ air" and "PipeWind v.2" — hobby
  bellows build log; weighted vs. sprung tradeoffs, over-pressure relief valve
  design. https://ensemblebot.quadrivium.dk/organ-projects/pipewind-organ-blowers ,
  https://ensemblebot.quadrivium.dk/organ-projects/pipewind-organ-blowers/pipewind-v-2
- A.J. Taylor, "Pipe Organ Reservoir Resonance," Institute of Acoustics
  proceedings — resonant frequency formula for a weighted reservoir.
  https://www.ioa.org.uk/system/files/proceedings/aj_taylor_pipe_organ_reservoire_resonance.pdf
- Firgelli Automations, "Organ Bellows: How Pipe Organ Bellows Work" — wind
  pressure unit conversions, feeder/reservoir role split, calcant history.
  https://www.firgelliauto.com/blogs/mechanisms/double-organ-blowing-bellows

## Self-playing organs and related mechanisms
General knowledge of barrel organs, fairground/punched-book organs, player
pianos, cuckoo-clock bellows/whistles, and church-organ stop action — not tied
to a single source consulted this session; cross-checked for consistency
against the wind-system and pipe-acoustics sources above.

## Known failure modes and lessons (forum/article commentary, public)
All of these are publicly posted discussion/commentary, not the plans
themselves — consulted specifically because Lewis paid for and could not use
John Smith's plans, so the goal was to learn from *documented problems*, not
from the plans' content.
- John Smith, reply posted to Mechanical Music Digest, 2001-07-19 — the
  designer's own comments on which dimensions are actually critical and his
  compact-vs-traditional-proportion trade-off reasoning.
  https://mmdigest.com/archives/Digests/200107/2001.07.19.02.html
- "Review: John Smith 20-Note Busker Organ," Mechanical Music Digest,
  2001-01-21 — a builder's detailed account of plan ambiguities, the
  crankshaft/pressure-box clearance issue, gasket/weatherstripping failure,
  and unspecified miter angles.
  https://mmdigest.com/archives/Digests/200101/2001.01.21.05.html
- "John Smith 20-Note Organ," Mechanical Music Digest, 1999-05-11 — an early
  builder's account of balsa languid/lip failure and the subsequent plan
  revision to hardwood.
  https://mmdigest.com/archives/Digests/199905/1999.05.11.07.html
- Melvyn Wright, "How to improve your John Smith organ," melright.com — common
  bellows failure causes and the staged isolation test procedure (feeders,
  reservoir, pressure box, pipes, each tested independently before the next
  is connected).
  http://www.melright.com/busker/jsart77.htm
- Melvyn Wright, "The John Smith Busker Organ — Curing air leaks,"
  melright.com — the ear-tube leak-finding technique, the "don't dunk bellows
  in a bathtub" warning, and MDF/porous-board sealing guidance.
  http://www.melright.com/busker/airleaks.htm
- Busker Organ Forum (Tapatalk) threads: "Newbie about to build a John Smith
  Senior 20," "My busker build in New Zealand," "David's topsy 3 progress and
  miscellany," "Topsy 3 Pipe Tubing size" — modern (2024) builder logs
  confirming the same bellows/spring/tubing-size issues persist, including a
  direct report of insufficient air for simultaneous pipes.
  https://www.tapatalk.com/groups/buskerorgan/

## IP and attribution policy — read before adding anything here

Lewis paid for a set of commercial plans (John Smith's "Basic 20-Note" organ,
sold via Roll Cutter) and found them unusable. That means two things for this
repo, going forward:

1. **Nothing in this project is derived from, traces, or reproduces any
   dimension, drawing, cut list, or part geometry from a paid/proprietary
   plan set** — John Smith's, Höffle's book, or anyone else's. Everything
   under `config/`, `tools/pipe_scale/`, `jigs/`, and `generated/` is built
   from first-principles acoustics (Newton/Rayleigh pipe-resonance physics)
   and generic, decades-old organ-building knowledge that's described in
   professional/academic sources with no commercial plan attached
   (Craftsman Pipe Organs' public educational pages, the Rucz et al. 2023
   acoustics paper, Pasi Organs' published scale tables, general pipe-organ
   wind-system references). None of those are selling a "build this exact
   organ" product — they're explaining the underlying physics, which isn't
   copyrightable regardless.
2. **References to the John Smith organ, Höffle's organ, or the Nottinghack
   laser-cut organ in `01-history-and-precedents.md` are historical
   commentary only** — what a published journal article (COAA, a third-party
   reviewer) said about a design exists, same as a book review describing a
   novel's plot. We do not copy their drawings, their specific dimension
   tables, or their part lists, and nothing in `tools/pipe_scale` or
   `config/` was built by reading or reverse-engineering Lewis's purchased
   plan set. If that's ever ambiguous for a specific claim, cut the claim
   rather than keep it.
3. Going forward, treat **any paid, printed, or "plans for sale" organ-
   building product as off limits to consult at all** for this repo, even for
   "just the general idea" — use free/open sources (academic papers,
   educational pages, out-of-copyright historical texts, forum build logs
   posted as personal documentation) only.

## Water-sealed bucket test rig ("gasometer" / Hydraulis principle) (2026-12-31)
- Project Gutenberg, *The Pneumatics of Hero of Alexandria* (translated from
  the original Greek), section 76, "An Altar Organ blown by manual Labour" —
  the ancient primary-source description of the Hydraulis's water-sealed
  wind-steadying vessel.
- Craftsman Pipe Organs, "How the Hydraulis Steadied Wind" — modern
  explanation/synthesis of the Hydraulis's water-seal wind system and its
  parallel to a weighted bellows reservoir.
- Hackaday, "Building A Gasometer To Store Wood Gas And Other Bio-Fuels";
  mechanisms.wiki, "Gasometer: how it works in 3D" — general gasometer
  (water-sealed floating bell) construction and pressure-by-weight principle.
- goldenpolliwog.neocities.org, "fause trompe on the pump" — a hobbyist blog
  documenting a bucket pushed into a water tub to pressure-test a toy pipe
  organ, plus a Bernoulli-entrainment "trompe" idea for self-refilling air
  supply from falling water; direct confirmation this works at our exact
  scale, independent of the historical/industrial sources above.
- I Forge Iron forum, "water bellows" thread — practical construction notes
  for a two-bucket tandem water-bellows system (valve/hose bore sizing,
  continuous-supply tradeoffs), applied here to the test-pressure rig rather
  than a blacksmith's forge.

## Engraving, joints, and voicing registration (2026-12-31)
- Helmholtz pitch notation (standard, public-domain musicological
  convention) — basis for the dot-above/below-letter octave marking on each
  pipe's foot engraving.
- The laser-cut-box-generator convention of placing panel names/index marks
  on a non-visible (inside) face, and standard finger-joint sizing rules
  (odd finger count so both ends of an edge match; kerf compensation by
  growing tabs/shrinking slots by kerf/2 per shoulder) — observed across
  multiple independent, freely-available box generator tools, treated as
  established common practice, not any one tool's proprietary method.

## Bent/mitered pipes (2026-12-31)
- John W. Coltman, "Compensating for miter bends in cylindrical tubing,"
  *J. Acoust. Soc. Am.* 121(5), 2007 (letter) and the longer CCRMA-hosted
  version "Acoustic properties of miter bends" — the acoustic-shortening
  physics and compensation techniques this project's bend correction and
  deflector design are adapted from.
- Craftsman Pipe Organs, "Why Pipes Are Mitered" — general organ-building
  context for why and how pipes get mitered.
- Mechanical Music Digest, "Mitering Organ Pipes," 2000-01-11 — public forum
  discussion of bend-angle choices in small hobby organs generally (not any
  specific paid plan's content); the source for "two 45° bends beats one
  90°" being a commonly discussed preference.

## Pipe tuning mechanisms (2026-12-31)
- Craftsman Pipe Organs, "Tuning Devices by Pipe Type," "Wood Pipe Stopper and
  Cap Faults," "Leathered Wooden Pipe Stoppers," "Bass and Treble Tuning
  Devices" — tuning device taxonomy by pipe type, documented stopper/slide
  drift failure modes and their causes (worn leather, not the movable design
  itself), why large pipes' slides get clamped/taped.
- Wikipedia, "Pipe organ tuning" — tuning tool/technique summary by pipe
  construction type.
- PJM Organs, "Flute Stops" — stopper leather service-life and drift symptoms
  in practice.

## Program readers, MIDI hardware, and roll/paper sourcing (2026-12-31)
- Brother/Graphtec/Siser/Vinyl Express roll-feed vinyl cutter manuals — per-load
  maximum feed length (~1–1.8m) and page-length/pre-feed settings, basis for
  the "splice or reload past ~1-2m" finding.
- W.B. White, *Piano Playing Mechanisms* (1925), pianola.ca "Tracking Device:
  Theory and Design," and player-care.com's player-piano rebuilding guide —
  tracker-bar/pouch-valve design, confirming the seal that matters is at the
  valve, not the paper-to-bar fit.
- Raspberry Pi Forums ("How can i control 100 solenoids from a single
  Raspberry Pi," "512 simultaneous output"), playerpianos.co.uk blog,
  benpatterson.org "Piano" project log, itechguides.com's writeup of
  GotGaMeR's Arduino solenoid piano rig — DIY solenoid-driver hardware
  patterns (shift registers + transistor/driver ICs; Pi for storage/UI,
  microcontroller for timing).

## Naming check (2026-12-31)
Collision searches run before naming this repo: "Windwright" (taken, coding-
education game, different field but same word-shape), "Grindwright" (taken,
GitHub dev-tooling project, same general field — rejected), "Pipewright"
(taken multiple times, MLOps/CI-CD tools, different field), "Windforge" (taken,
2013 Steam game + a wind-siting SaaS, different field), **"Barrelwright"**
(a small oak-barware storefront at barrelwright.com, different field, no
software/GitHub/organ hit) — selected as the working codename.
