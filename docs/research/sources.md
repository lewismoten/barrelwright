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

## Crank/drivetrain and speed regulation (2026-12-31)
- Wikipedia, "Barrel organ" — documents the standard crank→bellows→worm-
  gear→barrel mechanism, specifically that a worm gear on the crankshaft
  turns the barrel slowly. https://en.wikipedia.org/wiki/Barrel_organ
- "Dutch street organs are book-operated, pumped by a hand crank on a large
  fly-wheel" and the auxiliary-motor/flywheel-belt note, Carousel Organ
  Association of America (COAA) journal, Stanford-hosted PDF.
  https://stacks.stanford.edu/file/druid:tq416pk1411/jan_feb-05.pdf
- Mechanical Music Digest, "Hand-Cranked Organs — Practical Considerations"
  thread, 1998.10.05.11 — builder's plain-language explanation of flywheel
  energy buffering paired with gear-ratio choice.
  https://mmdigest.com/archives/Digests/199810/1998.10.05.11.html
- Maikstrings glossary, "Barrel organ" — documents the even-cranking-speed
  failure mode directly (cranking too fast/slow changes tempo and pitch).
  https://maikstrings.com/glossary/barrel-organ.html
- US Patent 648,193 (1900), "Speed-Governor" — a centrifugal/flyball
  governor patented specifically for street-pianos and barrel-organs,
  documented here as the real upgrade path beyond flywheel+gearing.
  https://patents.google.com/patent/US648193A/en
- Flywheel sizing formulas (coefficient of speed fluctuation, ΔE=Iω²Cs,
  solid-disc/rim-hoop inertia, hoop stress), cross-checked across multiple
  independent, free mechanical-engineering educational sources: mechguru.com
  ("Flywheel Design Calculation – Simplified"), Engineers Edge ("Flywheel
  Mass Size Design Equation and Calculator"), 1stop.tools ("Flywheel Sizing
  Calculator"), mechsimulator.com ("Flywheel Energy Storage — Kinetic Energy
  & Moment of Inertia"), uncodemy.com ("Flywheel Energy and Size
  Calculator"). Standard torsion-shaft sizing formula (τ=16T/πd³) is
  likewise generic solid-mechanics, not organ-specific.
- Stroboscope/marked-disc RPM verification (the build-stage test/jig):
  Tembrica, "Measure RPM Online — Strobe Tachometer" (camera-marker,
  printable stroboscope disc, and phone-gyroscope modes);
  "RPM Meter: Stroboscope" and "Strobe Light – RPM Meter" (Google Play
  apps implementing the same camera/strobe-freeze principle); Reddit
  r/audiophile thread confirming an iPhone slow-motion camera against a
  printed stroboscope disc matches a commercial KAB Speedstrobe reference;
  YouTube, "Make your own LED Stroboscope (for a safety system)" — a
  from-scratch 555-timer/microcontroller stroboscope build, confirming the
  general, non-proprietary nature of the technique.
  https://timbrica.com/en/tachometer ,
  https://play.google.com/store/apps/details?id=tachometer.rpmmeter.stroboscope.strobelight.rotationspeed.contactlesstachometer ,
  https://play.google.com/store/apps/details?id=zsmapps.rpm.meter.tachometer.flashlight ,
  https://reddit.com/r/audiophile/comments/jr4sf6/using_the_iphone_camera_as_a_strobe_for_measuring ,
  https://youtube.com/watch?v=XuZuNwRnBFQ

## Builder success factors: beginner failure points, bellows materials,
## restoration-community crossover, household QC, build order (2026-12-31)
- H. C. Beckman, "John Smith Universal (20-26) Organ," COAA journal #31 —
  stiffener-too-close-to-fold-edge bellows mistake, the shallow-saw-kerf
  drilling-alignment trick for the tracker bar.
  https://coaa.us/index_archive/Issues_31_to_40/John%20Smith%20Universal%20(20-26)%20Organ,%20H%20C%20Beckman_%20_31.pdf
- Howard Wyman, "Building a Wurlitzer 105 Band Organ," COAA journal #5-6-7 —
  reasoning for building test pipes before the case/bellows, mouth-blown
  first test, a wind chest doubling as a test box, single-pipe vs.
  in-concert sound.
  https://coaa.us/index_archive/Issues_1_to_10/Building%20a%20Wurlitzer%20105%20Band%20Organ%20-%20Parts%20I-3%20Howard%20Wyman_%20_5-6-7.pdf
- Burl Updyke, "Build Your Own Band Organ," COAA journal #48 — digital
  caliper/feeler-gauge-set recommendation, manometer/Magnehelic gauge
  options, "don't expect to be impressed by a single pipe," pressure-box
  sealing tips.
  https://www.coaa.us/index_archive/Issues_41_to_50/Build%20Your%20Own%20Band%20Organ,%20Burl%20Updyke%20_48%20Wurlitzer%20105%20type.pdf
- Busker Organ Forum (Tapatalk) threads: "First toot" (windy-pipe-debris
  diagnosis, balsa-vs-hardwood durability), "How realistic is my plan? Need
  help" ("build 3 or 4 pipes first, test, then build all"; caution against
  improvising mid-build), "John Smith Busker - questions before starting the
  build" (voicing-box-before-windchest advice, valve footprint before box
  layout), "Bellows/Blackout Cloth" (don't cheapen out on bellows material
  for a first organ), "John Smith 20er tracker bar" (abandoned from-scratch
  tracker design due to inaccessible internal valves).
  https://tapatalk.com/groups/buskerorgan/first-toot-t776.html ,
  https://tapatalk.com/groups/buskerorgan/how-realistic-is-my-plan-need-help-t1105-s20.html ,
  https://tapatalk.com/groups/buskerorgan/john-smith-busker-questions-before-starting-the-bu-t1051.html ,
  https://tapatalk.com/groups/buskerorgan/bellows-blackout-cloth-t962.html ,
  https://tapatalk.com/groups/buskerorgan/john-smith-20er-tracker-bar-t1028.html
- Craftsman Pipe Organs, "Gasket Material Substitutions," "Why a Pipe Organ
  Develops Dead Notes," "Pipe Voicing" (via martinottpipeorgan.com mirror of
  the same voicing-symptom framework) — leather-vs-cloth gasket ranking,
  dead-note scoping-before-diagnosis method, symptom→cause→fix voicing
  table.
  https://craftsmanpipeorgans.com/organ-building-materials/gasket-materials-in-restorations ,
  https://www.craftsmanpipeorgans.com/services/repair-emergency/diagnosis/pipe-organ-develops-dead-notes
- martinottpipeorgan.com, "Pipe voicing: how organ builders shape pipe
  tone" and "Organ pipe mouth parts explained" — symptom/cause/fix table and
  the "listen in order" (speech, steadiness, tone, rank consistency)
  checklist.
  https://martinottpipeorgan.com/pipe-voicing ,
  https://martinottpipeorgan.com/organ-pipe-mouth-parts-explained
- The Organ Forum (organforum.com), "Bellows Leather" and "Bellows cloth"
  threads — leather grades per bellows part (rib/gusset/valve), hide/fish
  glue for reversible joints, synthetic-cloth durability warning.
  https://organforum.com/forums/forum/organ-building-repair-restoration/pipe-organs-aa/39736-bellows-leather ,
  https://organforum.com/forums/forum/organ-building-repair-restoration/pipe-organs-aa/34164-bellows-cloth
- pipeorgan.org, "Rubber Cloth Study – Report" (reed-organ restoration
  materials-science project) — rubber cloth as a working leather substitute
  over decades, PVC-cement-fume incompatibility with modern rubber cloth's
  coating.
  https://pipeorgan.org/wp-content/uploads/2022/10/Rubber-Cloth-Study-%E2%80%93-Report.pdf
- player-care.com, "Rebuilding Standard Valves," "Pouches and Sealing" —
  valve-leather porosity/sealant trade-off (soft and slightly porous beats
  over-sealed and stiff), bleed-sizing philosophy.
  https://player-care.com/standard_valves.html ,
  https://player-care.com/pouches-and-sealing.html
- dawkes.co.uk, "Tool Spotlight: Testing Feeler Holder" — household-material
  feeler-gauge practice (mylar, cellophane, cassette tape, cigarette paper)
  adapted here to playing cards/loyalty cards as a known-thickness DIY
  feeler gauge.
  https://dawkes.co.uk/sound-room/tool-spotlight-testing-feeler-holder-fd35
- Hunker, "How To Make Leak-Detection Soap"; Drive On Wood forum, "Best
  recipe for air leak solution" — household soap-bubble leak-test recipe and
  application technique, as a second/complementary method to the existing
  ear-tube technique.
  https://www.hunker.com/13417536/how-to-make-leak-detection-soap/ ,
  https://forum.driveonwood.com/t/best-recipe-for-air-leak-solution/1958
- techbloat.com, "Homebrew pipe organ" — independent, non-plan-specific
  confirmation of validate-small-then-scale build order (one octave of pipes
  on a temporary wind supply, then a small test chest, before the full rank
  and case).
  https://www.techbloat.com/homebrew-pipe-organ.html
- orguesquimperois.free.fr, "HOW TO BUILD A CRANK ORGAN" (freely published
  personal-site construction manual, general build-order guidance only, no
  dimensions consulted) — build order placing pipes/blower/blower-activation
  before tuning.
  http://orguesquimperois.free.fr/organ%20construction%20manual.pdf

## Case/base structural sizing and busker-organ carry rigs (2026-12-31)
- theplywood.com, "Best Plywood Thickness for Shelves: 1/2 vs 5/8 vs 3/4
  Inch" — plywood shelf span-vs-thickness chart summarizing APA (The
  Engineered Wood Association) PDS-2020 minimum design-stiffness values and
  the common cabinetry sag limit (span/240); basis for this project's
  adapted 40:1 span:thickness "needs a center brace" threshold for case
  panels in `docs/design/11-case-and-base-generator.md` (a general-practice
  shelf-span number, explicitly adapted and not a case-specific engineering
  calculation — flagged as such in that doc).
  https://theplywood.com/best-plywood-thickness-for-shelves
- Dean Organ Builders, "Street Organs, Barrel Organs, Monkey Organs, Busker
  Organs, Hand Cranked Organs" — describes a hand-turned roll-playing
  busker organ as light, compact, and carried by shoulder strap; direct
  confirmation strap-carry is an established, not novel, form factor for
  this class of instrument.
  https://deanorganbuilders.co.uk/street_organs1.htm
- Tim Wagner, "A Wagon for 'Finster'," *Carousel Organ Association of
  America* journal (COAA), issue #43 — documents a commercial 20-note
  "bauchorgel" (belly organ) at 12 pounds with a leather neck strap and
  side crank for mobility, plus the author's own cart-frame build (2x4
  lumber frame, 1/4in plywood cap, screwed rather than glued fasteners "in
  case disassembly was needed") — cited only for the documented weight
  figure and the screwed-not-glued construction choice, not copied as a
  plan.
  https://coaa.us/index_archive/Issues_41_to_50/A%20Wagon%20for%20''Finster''_%20Tim%20Wagner,%20_43%20crank%20organ.pdf
- Melvyn Wright, "The John Smith Busker Organ — Box cart," melright.com —
  documents a combination storage/transport case-and-cart: external
  framing, raised base panel, lawn-mower wheels on a steel rod axle
  retained with washers and hitch-pin clips, and a removable handle held by
  bolt-and-plywood hand-screws threaded into T-nuts — consulted for the
  bolted/pinned (not glued) disassembly pattern, same public-commentary
  basis as the other melright.com citations already in this file.
  http://melright.com/busker/jsart67.htm

## Program-reader generator: roll geometry preset + example tune (2026-12-31)
- Wallace Venable, "Smith-20.gam" — a freely-posted Noteur/MIDIBoek gamma
  (scale/layout) text file, comment: "Layout uses a 140 mm wide roll with
  4 mm holes." Basis for `tools/program_reader/roll.py`'s
  `JOHN_SMITH_BUSKER_COMPATIBLE_PRESET` default (140mm roll width, 4mm
  hole diameter) — a single freely-published dimension pair, not the
  paid plans themselves and not the actual tracker-bar hole-position
  table (which this generator does not reproduce; track positions are
  computed fresh, evenly spaced across the configured width). Consistent
  with the existing IP policy below: the fact "this format uses 140mm
  paper and 4mm holes" is public technical commentary, same category as
  everything else already cited in this file.
  http://www.wallace-venable.name/mechanical-music/Smith-20-gam.txt
- Mechanical Music Digest, "20-note Organ Music Roll Dimensions"
  (2010.04.30.03, Wallace Venable) — general confirmation that 20-note
  roll dimensions vary by manufacturer/format (110mm/3mm "standard 20er"
  vs. 140mm/4mm John Smith/Busker format), used only to confirm the
  140mm/4mm pairing is a real, documented format and not a single typo'd
  source. https://www.mmdigest.com/archives/Digests/201004/2010.04.30.03.html
- Paul Senger, "Building the John Smith Organ" (already cited above) —
  independently confirms the 4mm tracker-hole size (with a larger 6mm
  variant historically used for the three bass notes, later revised back
  to 4mm with a slotted hole) for the same John Smith/Busker format.

## Accompaniment catalog + note-selection optimization analysis (2026-12-31/2027-01-01)
Sources for `accompaniments/catalog.json`'s 22 catalogued tunes and
`docs/research/08-note-selection-optimization.md`'s analysis, beyond the
sourcing policy already established in `docs/design/05-...md`:

### Real, downloaded public-domain source MIDI (6 tunes, `accompaniments/source_midi/`)
- Mutopia Project, piece #263, "The Entertainer," Scott Joplin (c. 1902) —
  Copyright: Public Domain. https://mutopiaproject.org/cgibin/piece-info.cgi?id=263
- Mutopia Project, piece #23, "Maple Leaf Rag," Scott Joplin (c. 1899) —
  Copyright: Public Domain. https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=23
- Mutopia Project, piece #626, "The Stars and Stripes Forever," John
  Philip Sousa (1896, pub. 1897) — Copyright: Public Domain.
  https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=626
- Mutopia Project, piece #625, "The Liberty Bell March," John Philip
  Sousa (1893) — Copyright: Public Domain.
  https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=625
- Mutopia Project, piece #1321, "The Washington Post," John Philip Sousa
  (composed 1889) — composition PD by age/pre-1929 publication; this
  specific Mutopia engraving is tagged CC BY-SA 3.0 (not their usual PD
  tag), attributed accordingly in `accompaniments/catalog.json`.
  https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=1321
- Mutopia Project, piece #519, "The Blue Danube Waltz (main theme),"
  Johann Strauss II (1867), arr. N. Kouremenos — composition PD by
  age/pre-1929 publication; this engraving is tagged CC BY-SA 4.0,
  attributed accordingly. https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=519
- These 6 MIDI files were downloaded directly and their note-on/off
  pitch+duration data parsed programmatically with `mido` (no manual
  re-entry) to build both `tools/program_reader/tunes/*.json` (melody
  line only) and the real chord data used in
  `docs/research/08-note-selection-optimization.md` (both hands,
  combined by tick, via `tools/note_optimization/analyze.py`'s
  `load_real_chords_from_midi`).

### This project's own manual transcriptions (8 folk/traditional tunes)
Each transcribed as the well-known melody's plain scale-degree pattern
(not copied from any single modern edition's engraving), per the same
caution already applied to the existing Twinkle Twinkle entry:
- "Yankee Doodle" — https://en.wikipedia.org/wiki/Yankee_Doodle
  (documents disputed, always-anonymous colonial-era origin)
- "Oh! Susanna," Stephen Foster, 1848 —
  https://www.loc.gov/item/ihas.100010407 ,
  https://library.pitt.edu/foster-songs
- "Camptown Races," Stephen Foster, 1850 —
  https://en.wikipedia.org/wiki/Camptown_Races
- "Pop! Goes the Weasel" — https://en.wikipedia.org/wiki/Pop!_Goes_the_Weasel
  (mid-19th-century English country-dance tune, Roud 5249)
- "Frère Jacques" — https://en.wikipedia.org/wiki/Fr%C3%A8re_Jacques
  (traditional French round, in print since at least the 18th century)
- "London Bridge Is Falling Down" —
  https://en.wikipedia.org/wiki/London_Bridge_Is_Falling_Down
  (Roud 502, recorded since at least the 17th-18th century)
- "Mary Had a Little Lamb" — https://en.wikipedia.org/wiki/Mary_Had_a_Little_Lamb
  (poem 1830, Sarah Josepha Hale; tune a long-standing anonymous melody)
- "When the Saints Go Marching In" —
  https://www.umcdiscipleship.org/articles/history-of-hymns-when-the-saints-go-marching-in ,
  https://www.songhall.org/profiles/when-the-saints-go-marching-in
  (traditional spiritual, documented print variants 1896/1908/1923/1927)

### Catalogued but not yet transcribed (7 tunes, metadata-only entries, PD basis only)
- "Turkey in the Straw" — https://en.wikipedia.org/wiki/Turkey_in_the_Straw
  (melody traced to "Zip Coon," first published c. 1834)
- "Entrance of the Gladiators," Op. 68, Julius Fučík (1897, pub. 1899) —
  https://musopen.org/music/42868-entrance-of-the-gladiators-op-68
- "Over the Waves" ("Sobre las Olas"), Juventino Rosas (1888) —
  https://wsmamusic.org/files/2025/07/Suggested-Repertoire-for-String-Events-Sheet1-4.pdf
- "Can-Can" (Infernal Galop, from *Orpheus in the Underworld*), Jacques
  Offenbach (1858) — same source as Over the Waves above.
- "Old MacDonald Had a Farm" —
  https://en.wikipedia.org/wiki/Old_MacDonald_Had_a_Farm
  (standardized form first printed 1917 as "Ohio"/"Old Macdougal" in
  *Tommy's Tunes*, earlier variants traced to the 1700s-1880s)
- "Row, Row, Row Your Boat" —
  https://en.wikipedia.org/wiki/Row_Row_Row_Your_Boat
  (tune printed 1881, credited Eliphalet Oram Lyte, d. 1913; words 1852)
- "Skip to My Lou" — https://en.wikipedia.org/wiki/Skip_To_My_Lou
  (earliest documented print 1911, L.D. Ames, Journal of American
  Folklore; recorded commercially 1927)
- "Old Folks at Home" ("Swanee River"), Stephen Foster, 1851 —
  https://guides.loc.gov/stephen-foster

### Note-selection optimization analysis tooling
- `mido` (pure-Python MIDI library, MIT license, PyPI) — used to parse
  the 6 downloaded Mutopia MIDI files programmatically; no song data was
  entered or guessed by hand for those 6 pieces.

### Example tune: "Twinkle, Twinkle, Little Star" / "Ah! vous dirai-je, maman"
Public-domain status verified before adding `tools/program_reader/tunes/
twinkle_twinkle_little_star.json`, per the sourcing policy in
`docs/design/05-program-readers-and-roll-options.md`:
- Britannica, "Ah, vous dirai-je, Maman" — melody first published without
  words in 1761 in *Les Amusements d'une Heure et Demy* (attributed to
  Boüin); composer unknown/anonymous.
  https://www.britannica.com/topic/Ah-vous-dirai-je-Maman
- Britannica, "Did Mozart Write 'Twinkle, Twinkle, Little Star'?" —
  explicitly confirms Mozart's K.265/300e variations (c.1780–82) are
  variations on a pre-existing folk tune, not its composition.
  https://www.britannica.com/story/did-mozart-write-twinkle-twinkle-little-star
- IMSLP, "12 Variations on 'Ah, vous dirai-je maman', K.265/300e (Mozart,
  Wolfgang Amadeus)" — the variations themselves, public domain (Mozart
  d. 1791).
  https://imslp.org/wiki/12_Variations_on_%27Ah,_vous_dirai-je_maman%27,_K.265/300e_(Mozart,_Wolfgang_Amadeus)
- Rebekah Maxner, "Twinkle, Twinkle, Little Star Part III/V" — detailed
  print-history timeline (1761 first instrumental print, 1774 first print
  with lyrics as "La Confidence naïve"), cross-checking the Britannica
  dates.
  https://rebekah.maxner.ca/2022/04/18/twinkle-twinkle-little-star-part-iii-the-ultimate-guide-to-this-tune-in-our-culture-printables
- The MIDI note sequence in the tune JSON is this project's own
  transcription of the tune's well-known scale-degree pattern (transposed
  to C major, natural notes only, to fit the existing example configs
  without accidentals) — not copied from any single modern typeset
  edition's engraving, per `05-...md`'s caution that an *arrangement* of a
  public-domain tune can carry its own separate copyright even when the
  tune's age can't.

## Historical (pre-1929, public-domain) organ-building literature (2026-12-31)

Lewis found that archive.org hosts 61 books under the subject "Organ
(Musical instrument) — Construction"
(https://archive.org/search?query=subject%3A%22Organ+%28Musical+instrument%29+--+Construction%22).
Full OCR text is fetchable directly via
`https://archive.org/download/<identifier>/<identifier>_djvu.txt`; the
full list via
`https://archive.org/advancedsearch.php?q=subject%3A%22Organ%20(Musical%20instrument)%20--%20Construction%22&fl[]=identifier&fl[]=title&fl[]=year&rows=61&output=json`.
Four books, all published 1881–1919 (well before the 1929 US public-domain
bright line), were mined this session; full writeup with every claim tied
to a specific line number in `docs/research/09-historical-organ-building-
literature.md`.

- George Ashdown Audsley, *The Art of Organ-Building* (1905), identifier
  `gri_33125010939367`. https://archive.org/details/gri_33125010939367/ —
  six-factor voicing model corroboration (languid-thickness ratio, 1/4
  cut-up standard), the concussion-bellows (lines 45184–45237), F. E.
  Robertson's weighted-vs-sprung-reservoir argument (lines 44617–44624),
  the direct/inverted-rib mechanism dispute (lines 44656–44673). Checked
  for a companion volume under a different identifier
  (`creator:"Audsley, George Ashdown"` search) — none found; this is a
  single-item scan, not split across volumes.
- George Ashdown Audsley, *The Organ of the Twentieth Century* (1919),
  identifier `organoftwentieth00auds`.
  https://archive.org/details/organoftwentieth00auds — wind-trunk sizing
  guidance ("capacious and as short and direct as practicable," line
  37507).
- John W. Hinton (published as "Dick"), *Practical Organ-Building* (1881),
  identifier `practicalorganbu00dick_0`.
  https://archive.org/details/practicalorganbu00dick_0 — the voicing/
  tuning chapter (lines 5642–6121: six-factor checklist, nicking,
  wind-gauge/manometer, loud/soft troubleshooting), the bellows/trunk/
  frame chapter (lines 3729–3995: reservoir/feeder sizing rules of thumb,
  Cummins's reversed-rib construction, the spring-loaded safety-valve
  mechanism), the 2-inch-wind cut-up example (line 7473), the wind-trunk
  mitre-bend note (lines 4070–4078).
- [Edwards], *Organs and Organ Building* (1881), identifier
  `organsorganbuild00edwa`. https://archive.org/details/organsorganbuild00edwa
  — the anemometer/wind-trunk chapter (lines 3955–4064: wind-trunk
  shortness rule, a by-division wind-pressure table — flagged low-
  confidence, OCR-garbled digits).

Not mined this session (candidates for future work, deprioritized as
title/metadata suggests terminology/history/bibliography over construction
detail): `explanationoforg00lochiala`/`cu31924022420800` (1888, duplicate
identifiers for the same stop-names book), `reforminorganbui00cassiala`
(1888 lecture), `organwritingsoth00warmrich` (1898, a bibliography of
organ literature), `cu31924022450831` (1900 dictionary of organ stops).

OCR quality caveat (applies to every claim sourced to this section): all
four transcripts have real scanning errors (misread fractions, dropped
words, garbled digits). Every number cited in `09-historical-organ-
building-literature.md` is cross-checked against either a second passage
or our own `tools/pipe_scale/scale.py` physics, or explicitly flagged as
too OCR-uncertain to use precisely (the by-division pressure table, one
fraction in Robertson's worked example).

## Naming check (2026-12-31)
Collision searches run before naming this repo: "Windwright" (taken, coding-
education game, different field but same word-shape), "Grindwright" (taken,
GitHub dev-tooling project, same general field — rejected), "Pipewright"
(taken multiple times, MLOps/CI-CD tools, different field), "Windforge" (taken,
2013 Steam game + a wind-siting SaaS, different field), **"Barrelwright"**
(a small oak-barware storefront at barrelwright.com, different field, no
software/GitHub/organ hit) — selected as the working codename.

## Print/illustration toolkit (2027-01-01)
`book/print-room/` — "Organ-Print-Room," a vector illustration and print
toolkit Lewis built separately and contributed to this project: title
pages, chapter openers with illuminated capitals, borders/corners/
rosettes/flourishes, case and pipe ornament families, through-cut grille
patterns, and a pipe-label generator, all as editable SVG with OFL-licensed
fonts (Bodoni Moda, Cormorant Garamond). Its own README states the artwork
is original — not museum-photo reproductions or construction-plan
facsimiles — and credits:
- Smithsonian, Dumont-Noirtin barrel organ —
  https://americanhistory.si.edu/collections/object/nmah_605769
- Smithsonian, numbered roll 4067 (Celestina/Mandolina) —
  https://www.si.edu/es/object/celestina-or-mandolina-music-roll-4067%3Anmah_607722
- John Moran Auctioneers, hand-crank organ with fretwork and floral
  marquetry — https://www.johnmoran.com/auction-lot/a-hand-crank-barrel-organ_ACB468E880
- Melvyn Wright, *Music Roll and Organ Book Editor* instruction manual
  (scale/register configuration reference, not a construction plan) —
  https://melright.com/busker/editor/InstructionManual.pdf — confirmed
  live and publicly hosted 2027-01-01; this is the free manual for
  Wright's roll-editing software, unrelated to any paid plan or roll
  purchase.

See `book/print-room/README.md` for the toolkit's own full usage notes,
including explicit honesty caveats (openings are illustrative only, not
acoustically tested; pipe marks use a placeholder scale ID and a
deliberately incomplete example; case ornaments are a composition study,
not a drilling guide).

## Book technical-diagram figures (2027-01-01)
The 8 technical diagrams requested in GitHub issue #1 (`fig-pipe-anatomy`,
`fig-windway-registration`, `fig-finger-joint`, `fig-cardboard-net`,
`fig-bellows-reservoir`, `fig-crank-flywheel`, `fig-case-exploded`,
`fig-roll-and-spool`, `fig-tuning-jig`) were delivered by Lewis as
`book/images/fig-*.svg`. Per Lewis's own correction: these were
**generated directly as SVG markup** (procedurally authored vector paths
and cross-hatch patterns, the same general technique as `book/print-room/`),
**not** produced by an AI raster image generator and traced to vector.
`book/images/NEEDED-IMAGES.md`/`.csv` originally described a
prompt-to-raster-generator workflow; that text describes only the visual
target, not the production method actually used for these files — updated
2027-01-01 to say so plainly. Lewis noted he is doing a further revision
pass on these SVGs as of this entry.
