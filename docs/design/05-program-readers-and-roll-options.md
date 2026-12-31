# Program readers: barrel/roll/booklet and MIDI hardware options

Expands on `docs/research/04-self-playing-organs-and-related-mechanisms.md`'s
"swappable program reader" idea with the practical options for actually
sourcing/making each one, including the paper-length and pressure-seal
problems a roll-based reader runs into.

## Paper/vinyl-cut program media: the length problem

A vinyl cutter with a roll feeder doesn't cut one infinite continuous strip —
every roll-feed cutter we found specs a maximum per-load feed length (desktop
models cluster around **1–1.8 meters per load**, with a configurable "page
length" of 10–300cm cut in segments even when a longer roll is mounted) and
most require re-securing/re-threading the media to keep cutting past that.
So a continuous-roll tune longer than about a meter or two, on any desktop
vinyl cutter, means **either splicing cut sections together** (exactly how
Ian Dickinson's laser-cut organ handled a cutter bed narrower than a full
roll, per `docs/research/01-history-and-precedents.md`) **or reloading the
cutter partway through a tune.** Neither is a dealbreaker, but plan for it —
the roll-generator tool (not yet built, tracked in `docs/progress.md`) should
tile long rolls into cutter-load-length sections by default, with registration
marks so sections splice back together in the right order and alignment.

### Where to actually get long, thin paper

- **Register/adding-machine tape rolls** (thermal or plain, sold at any
  office-supply store) are already long, thin, continuous, and roll-mounted
  — a genuinely cheap, widely available stock for test strips and short
  tunes, though thermal tape degrades with heat/light over time so plain
  (non-thermal) rolls are the better long-term choice.
- **Kraft paper rolls** (packing paper, often sold at hardware/shipping
  stores) are wider and sturdier, better suited to a vinyl cutter that can
  cut card-weight stock, at the cost of being heavier per meter.
- **Making your own long stock** by taping standard sheets end-to-end before
  cutting works, but the taped splice becomes a stiff spot that can snag at
  the tracker bar — treat it as a fallback, not a first choice.

### The accordion-fold alternative (sidesteps the length problem entirely)

Large fairground/dance organs historically solved exactly this with a
**fan-folded punched book** instead of a continuous roll — ordinary
letter/A4-sized cardstock sheets, glued end to end and folded accordion-style,
read the same way a roll is read but stored and fed as a compact stack rather
than a single long strip. This avoids needing any special long paper stock at
all: every sheet is a normal size any printer or cutter handles, and a tune
of any length is just "more folded sheets," not "more roll length." The
tradeoff is a feed mechanism that reverses direction at each fold — the
read-head/tracker-bar throat (see below) needs smooth, rounded fold edges and
simple guide rails so a fold doesn't snag going through, same requirement for
either direction of travel.

## The "losing pressure at the feed-through" problem — already solved, just not obviously

Player-piano tracker bars answer this directly: **the seal that matters is
inside the valve mechanism (the pouch/valve under each tracker hole), not the
fit between the paper and the tracker bar itself.** The paper only needs a
close, smooth sliding fit against the tracker bar comb — small, continuous
air loss at that sliding interface is normal and already accounted for in
how these instruments are sized, not something that needs a true airtight
gasket. Practically, that means our tracker-bar throat (where the roll or
folded booklet enters and exits the pressure box) needs:

- A smooth, slightly recessed track the paper rides in (felt-lined, if
  available, from an old piece of thrift-store felt/fabric — not required,
  just reduces friction and the resulting wear)
- Close but not pinching clearance to the paper's actual thickness
- No separate gasket or seal at the entry/exit slots themselves — attempting
  to fully seal a moving paper feed is both unnecessary and a known source of
  jamming, per the general player-piano design knowledge above

This applies identically whether the program medium is a continuous roll or
a folded booklet — the throat geometry doesn't change, only how the stack is
stored outside the pressure box.

## MIDI controller hardware (optional stage 16)

All of these read a standard MIDI file and fire one solenoid valve per note,
replacing the barrel/roll reader without touching the wind system or pipes
(see `docs/design/02-build-stages.md`, stage 16).

| Option | Cost tier | Why / why not |
|---|---|---|
| **Arduino (Uno/Nano/Pro Micro) + 74HC595 shift registers + TIP120 transistor drivers** | Cheapest, most documented | The most common DIY player-piano/organ solenoid-driver pattern found in builder write-ups — a handful of shift registers daisy-chained lets one cheap microcontroller drive 20–26+ solenoids through only 3 GPIO pins (data/clock/latch), instead of needing one pin per note. Deterministic timing (no OS scheduling jitter) makes note-on/off timing more reliable than a full Linux board for this specific job. |
| **Raspberry Pi Pico (RP2040)** | Cheap, slightly more capable than Arduino | Same shift-register wiring pattern works; more RAM/flash and dual cores than most Arduinos, useful if MIDI parsing + solenoid timing need to run in parallel. No built-in storage slot or wireless — add an SD card module and/or a Bluetooth/WiFi add-on board if those are wanted. |
| **Raspberry Pi Zero / Zero W / Zero 2 W** | A bit more, but gets you a real OS | Worth it specifically when you want an SD card as normal file storage (just drag MIDI files onto it), a built-in web UI to pick a tune from a phone, and/or Bluetooth for a phone-app controller — the Zero W/2 W have WiFi+Bluetooth built in, no extra module needed. Documented builder pattern (playerpianos.co.uk, benpatterson.org): the **Pi handles file storage/UI/networking, a cheap microcontroller (Pico or Arduino) handles the actual solenoid-driving timing** — don't make the Pi itself bit-bang the shift registers at high rates, its OS isn't a real-time scheduler. |
| **SD card storage** | A few dollars | Works on any of the above (a simple SD breakout on Arduino/Pico, or just the Pi's own card slot) — lets the organ play a library of tunes with no computer attached, matching "self-playing" rather than "needs a laptop nearby." |
| **Bluetooth** | A few dollars (HC-05/HC-06 module on Arduino/Pico) or built-in (Pi Zero W) | Lets a phone act as the remote control/tune picker — pairs well with the Pi-handles-UI, microcontroller-handles-timing split above. |

**Recommended default for the base MIDI stage**: Arduino or Pico +
shift-register driver boards for the solenoids (cheapest, most reliable
timing, most prior art to copy from), with a Pi Zero W added only if SD-card
file browsing or Bluetooth control is wanted — not required for MIDI
playback to work at all. This mirrors the existing base-kit-vs-optional-
upgrade pattern used everywhere else in this project.

## Clear pressure box (a deliberate design option, not just the inspection window)

The pressure box lid already specs a small inspection window
(`docs/design/02-build-stages.md`, stage 6). We're explicitly supporting a
**fully clear pressure box** — not just a windowed lid — as a build option in
its own right: thrift-store picture-frame glass/acrylic or hardware-store
cast acrylic sheet, sized and sealed the same way as any other pressure-box
material (see `03-materials-matrix.md`'s air-tightness notes — acrylic is
non-porous, so it actually needs *less* internal sealing than cardboard or
plywood). Two real reasons to build it this way, not just a look:

1. **It's a built-in diagnostic aid.** Every leak-finding and valve-timing
   check in `04-tuning-and-verification.md` gets easier when you can watch
   the tracker/valve mechanism work instead of inferring it from sound and
   hose-hiss alone.
2. **It's a genuinely good demo piece.** A fully transparent pressure box
   makes the whole "how does a hand crank turn into music" mechanism visible
   while it's playing — worth highlighting in the three.js viewer as a
   distinct material variant, not only a laser/plywood vs. cardboard choice.

## A standardized test roll/booklet (its own small artifact)

Needed before any real tune can be punched: a short, deliberately simple
program covering (a) every note in the configured rank once, in order, and
(b) a couple of two/three-note chords exercising the multi-note pressure
check from `docs/design/04-tuning-and-verification.md`. This is generated
from the same `notes` config as the pipes themselves — one more consumer of
the single source of truth, same reasoning as the tracker-spacing argument in
`docs/research/05-known-failure-modes-and-lessons.md` (item 7). Tracked as a
`tools/pipe_scale` extension (not yet built — see `docs/progress.md`): given
a config, emit a minimal test-roll hole pattern alongside the pipe cut files,
and a printable hole-punch guide for it (see "hole-cutting" below).

## Public domain accompaniments (tunes to actually play)

The organ needs real music to punch, and anything copyrighted needs a
license this project has no business assuming it has — so the only tunes
this repo will ever ship as examples are ones confirmed public domain, not
just "an old song" or "a public-domain melody in someone else's copyrighted
arrangement" (arrangements/engravings can carry their own separate copyright
even when the underlying tune is PD — check the specific edition, not just
the tune's age). Legitimate free sources to pull from, each with its own
licensing model to verify per file before including anything in this repo:
- **Mutopia Project** — explicitly free sheet music/MIDI, each piece states
  its own license (many CC0/PD, some Creative Commons with attribution).
- **IMSLP (International Music Score Library Project)** — scores are tagged
  by jurisdiction-specific public-domain status; US public-domain cutoff
  (works published before 1929, updated annually) is the safest check to
  apply regardless of the uploader's own country tag.
- **MuseScore's public-domain/CC0 uploads** — filter explicitly by license,
  never assume "free to view" means free to redistribute.
No specific files are bundled into this repo yet; this section exists so
that whenever a real example tune is added, it's added with its specific
source and license recorded right next to it, not just "found online."

## Preview before you cut — a required software step, not an upgrade

Punching a real roll/booklet (or sending a vinyl cutter a multi-meter job)
should never be the first time anyone hears the arrangement. The viewer
(`viewer/`, not yet built beyond scaffolding — see `docs/progress.md`) is
planned to include a **MIDI/roll preview player**: load a tune, synthesize
it in-browser using each pipe's actual computed frequency (open vs. stopped,
from `pipes.json`) so the preview sounds like *this specific build's* note
set, not a generic piano — and only generate the physical cut file once the
preview sounds right. This turns "guess and cut" into "listen, then cut,"
directly answering the brief's own ask to "create your own and listen before
creating the plans."

## Live in-browser single-pipe SVG generator (built, `viewer/generator.js`)

A second, narrower "preview before you cut" surface, built this session
alongside the viewer: a panel in `viewer/index.html` that regenerates one
pipe's cuttable SVG instantly in the browser as you change inputs, no
server round-trip. This complements the tune/roll preview player above (not
yet built) rather than replacing it — this tool previews *one pipe's cut
geometry*, not a played sequence.

- **Physics and panel layout are ported to JS**, not reimplemented from
  scratch: `viewer/pipe_scale.js` mirrors `tools/pipe_scale/scale.py`'s
  formulas exactly (frequency, width scale, open/stopped sounding length),
  and `viewer/svg_export.js` mirrors `tools/pipe_scale/svg_export.py`'s
  panel layout. The Python CLI remains the batch/offline path for
  generating a whole rank of pipes at once; the browser tool is the
  interactive single-pipe/experimentation path — keep both in sync if the
  physics ever changes.
- **Inputs**: which note (dropdown over the loaded config's note list, or a
  free MIDI-number override), **body material** (trash/hardware/makerspace
  tier, affecting panel thickness/kerf/joint allowance), and a **separate
  lip/languid-edge material** selector (the edge where the air jet splits
  to form the edge tone — distinct from body material, see
  `docs/design/03-materials-matrix.md`'s pipe-cap/stopper and pipe-body
  rows).
- **Body material → kerf + joint allowance**: trash tier (hand-cut
  cardboard) has no kerf to compensate but still needs a glued overlap tab;
  hardware tier adds a rough hand/table-saw kerf allowance; makerspace tier
  uses the config's `fabrication.laser_kerf_mm` plus a finger/box-joint tab
  sized to material thickness (a standard box-joint rule of thumb — finger
  width ≈ material thickness — not anything specific to this project).
- **Lip material → cut-up adjustment**: a hardwood/crisp edge is treated as
  the baseline (factor 1.0, uses the stock `cutup_fraction`-derived value
  from `docs/research/02-pipe-acoustics-and-scaling.md` as-is); cork-faced
  and folded-cardboard lips get a small documented bump (+7%/+15%) on the
  reasoning that a softer/thicker edge needs more clearance for the air jet
  to attach reliably before the edge disrupts it. **This factor is a
  labeled engineering assumption, not a sourced constant** — no study was
  found quantifying it precisely, so it's a clearly-flagged rough
  adjustment in the physically sensible direction, not false precision.
  Real pipes still need the tuning jig's cut-and-check voicing loop
  (`jigs/tuning-jig.md`, `docs/design/04-tuning-and-verification.md`) to
  correct for whatever material actually ends up in hand.
- **Download**: a Blob + `URL.createObjectURL` download button, no server
  round-trip.
- Verified this session in a real browser: changing note/body/lip updates
  the summary line and the rendered SVG panel dimensions live, computed
  values cross-checked against the Python CLI's own output for the same
  note (C4/MIDI 60, stopped, matched to within Python-vs-JS rounding), and
  the download control fires correctly.

## Browser-based tuner (built, `viewer/tuner.js`)

A third in-browser "preview/verify before you cut or tune" surface: this
one implements `docs/design/04-tuning-and-verification.md`'s pitch-
verification procedure and `jigs/tuning-jig.md` directly in the viewer, so
the "cheap electronic tuner" those docs already recommend doesn't need a
separate phone app.

- **Reference tone**: an explicit "Play reference tone" button (distinct
  from the 3D view's click-to-hear preview, though both use the same
  `audio_preview.js` oscillator) plays the currently selected target pipe's
  `frequency_hz` for comparison. The "currently selected target pipe" is
  shared (`viewer/target_pipe.js`) between the 3D view (click a pipe box)
  and the generator panel (pick a note) — whichever you touched last is
  what the tuner compares against.
- **Live mic pitch detection**: gated behind an explicit "Start tuner /
  enable microphone" button — no permission prompt on page load. Uses
  `getUserMedia` → `AnalyserNode` → a dependency-free autocorrelation (ACF)
  pitch detector (trim near-silence, find the first correlation dip then
  the peak after it, parabolic-interpolate for sub-sample precision) — the
  standard, widely-documented browser-tuner technique, general DSP
  knowledge and not tied to any proprietary plan set (same attribution
  stance as everywhere else in this repo, `docs/research/sources.md`).
  Runs on a throttled `requestAnimationFrame` loop (every 3rd frame) since
  the O(n²) autocorrelation isn't free at a 2048-sample FFT size.
- **Display**: detected frequency in Hz, nearest equal-temperament note
  name, and cents sharp/flat **from the selected target pipe's
  `frequency_hz`** specifically (not just the nearest note) — plus a small
  needle meter for a quick glance while trimming.
- **Verified this session**:
  - The ACF detector was tested standalone (Node, not just in-browser)
    against synthetic sine waves spanning the pipe range (82–1047 Hz,
    covering the lowest stopped pipe to a high treble pipe): detected
    frequency was within **0.2% of true frequency in every case (≈0.2–3.1
    cents depending on the test tone)** — accurate enough to guide trimming
    well within a semitone, though a builder doing final fine voicing
    should still trust small back-and-forth trim/retest passes over a
    single reading, same as any cheap electronic tuner — and silence
    correctly returns "no pitch detected."
  - End-to-end in a real browser: target-sharing between the 3D view and
    generator panel works, "Play reference tone" fires with no errors, and
    the "Start tuner" button correctly requests `getUserMedia` and reports
    a clean, specific error when no microphone hardware is present (the
    sandboxed test browser has no virtual mic device — a real microphone
    on a real machine is needed to exercise the live-mic path end-to-end,
    which is expected and outside what an automated browser session can
    provide; the detector itself is verified separately per above).

## Hole-cutting tooling

Two real tiers, matched to the materials-matrix pattern used everywhere else:

- **Manual hole punch jig (trash/hardware tier)**: a single standard paper
  hole punch (or a leather hole punch for thicker card), guided by a printed
  template at the exact tracker spacing from the config — the template *is*
  the generated file here, not a physical tool to build. Slow for a full
  tune, entirely adequate for the test roll/booklet above and for a short
  arrangement.
- **An add-on semi-automated punch device (makerspace tier, future)**: a
  small stepper-driven paper feed plus a solenoid-fired punch, reading the
  same hole-pattern file the manual template uses, to punch a full-length
  roll or booklet without hand-aligning every hole. This is honestly a small
  CNC machine in its own right — tracked as a future sub-project in
  `docs/progress.md`, not part of the fool-proof base kit, for the same
  reason percussion and the conductor figure are deferred in
  `docs/design/00-overview-and-goals.md`: it's additive, not required to get
  a working organ, and shouldn't block the base kit's completion.

## Roll material: plastic is standard, not an upgrade

Commercial 20-note rolls are commonly punched on a **strong, waterproof
plastic** stock specifically chosen not to tear or shrink in use (card and
paper both do, over repeated winding and seasonal humidity swings) — this is
standard practice for the format this project targets for compatibility,
not a premium option. Equivalent accessible stock for this project:

- **Trash/hardware tier**: drafting mylar/polyester film (available at any
  art/drafting supply store, or reused from an old blueprint/overhead
  transparency) — doesn't tear or shrink, cuts and punches cleanly with a
  standard hole punch or craft knife.
- **Makerspace tier**: thin (0.25–0.5mm) PETG or polyester sheet, laser-cut
  or vinyl-cut — PETG in particular laser-cuts cleanly at this thickness
  without the melted-edge stringing thicker acrylic can show.
- Plain paper/card remains a valid **test-roll-only** material (cheaper for
  something you'll punch, test, and discard repeatedly while debugging a
  tracker bar) but isn't recommended for a roll meant to last.

## Spools and the roll box: buildable, not just bundled

A commercial roll purchase bundles a wound spool and a storage box with the
music — this project needs to generate plans for both, not just the roll's
hole pattern, so a builder isn't stuck sourcing a proprietary spool to play
music they made or arranged themselves. Both are straightforward parametric
parts, same config-driven approach as everything else:

- **Spool**: two end discs (diameter = roll width + a flange margin, laser-
  cut or 3D-printed, same drive-disc material options as
  `03-materials-matrix.md`'s pulley/drive-disc row) joined by a core dowel
  or tube sized to the tracker-bar take-up spindle. The core diameter sets
  the minimum bend radius the roll material has to tolerate without
  cracking — this is a real constraint for a stiffer plastic stock, and
  worth checking against the chosen roll material's own minimum-bend-radius
  spec before finalizing a core size, not just picking a size that looks
  right.
- **Roll box**: a simple open-ended sleeve or hinged-lid box, sized to the
  wound spool's diameter (which depends on roll length — see the duration
  budget below), generated using the same finger-joint/butt-joint choice as
  the pressure box.
- **Engraving on both**: title, duration, and note-count/scale compatibility
  (e.g. "20-note / 140mm") engraved directly on the spool end disc and the
  box lid — the same labeling problem a builder's own shelf of commercial
  rolls already solves by printing this on the box, and worth doing for a
  self-made roll for exactly the same reason (so a roll pulled off a shelf
  months later doesn't need to be threaded just to find out what it is).

## Designing within a duration budget (why commercial rolls charged by length)

The commercial pricing pattern described to us — price scales with roll
length/duration, a hard per-roll length ceiling, and the option to fit
several short pieces or one long one in that budget — isn't a sales
gimmick, it's a direct consequence of **physical roll length being the
scarce resource**: a longer tune needs more roll material, a bigger spool,
and a bigger box, and (per the vinyl-cutter research above) may cross the
per-load cutting-length limit on some fabrication paths. This project's roll
composer (below) should surface that same constraint directly — show the
running duration/length total as songs are added, against a configurable
target roll length — rather than letting a builder design a roll and
discover afterward it doesn't physically fit their spool or cutter.

## The website roll composer: design, preview, and punch, end to end

This is the natural extension of the "preview before you cut" principle
already established above, scaled up from one pipe's pitch to a whole
arrangement:

1. **Pick songs** from the public-domain accompaniment library (policy
   above) or upload your own arrangement (a MIDI file, transposed/mapped to
   the configured note scale).
2. **See the running length** against the target roll's physical budget as
   each song is added or removed — directly answering the "pick songs that
   fit the duration" workflow described to us, just computed instead of
   looked up on a price list.
3. **Preview the whole arrangement**, not just one pipe's pitch, using the
   same in-browser synthesis already planned for single-pipe preview —
   every pipe's real computed frequency, played back in the roll's actual
   note order and timing.
4. **Generate the punch file** once it sounds right: the hole-pattern SVG/
   template (manual-punch tier) or vinyl/laser cut file (makerspace tier)
   from `03-materials-matrix.md`'s program-reader row, plus the matching
   spool and box plans and their engraving, sized to the finished roll's
   actual length.

Not yet built — tracked in `docs/progress.md` as the natural successor to
the single-pipe browser generator that already exists in `viewer/`.


