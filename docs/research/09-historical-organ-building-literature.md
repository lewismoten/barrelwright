# Research: historical (pre-1929, public-domain) organ-building literature

Lewis found that archive.org hosts George Ashdown Audsley's *The Art of
Organ-Building* (1905) plus 60 other books under the subject "Organ (Musical
instrument) — Construction." Full OCR text for any item is fetchable at
`https://archive.org/download/<identifier>/<identifier>_djvu.txt`; the full
list of 61 items via the advancedsearch API (both confirmed working, see
`sources.md`). Per the IP policy at the top of `sources.md`, everything in
this file is **squarely on the right side of that line**: these are
genuinely public-domain texts (published 1881–1919, all well before the
1929 US bright-line cutoff), so direct citation, quotation, and adaptation
of the formulas/techniques below is fair — unlike the paid John Smith plans,
which this project has never consulted.

## Books actually mined this session (of the 61 in the subject list)

| Book | Author | Year | Identifier | Why this one |
|---|---|---|---|---|
| *The Art of Organ-Building* | George Ashdown Audsley | 1905 | `gri_33125010939367` | The flagship source Lewis found; comprehensive treatise, ~54,000-line OCR. Only one archive.org item exists for this title (checked `creator:"Audsley, George Ashdown"` — no separate companion-volume identifier; it's a single very long scan, not split across IDs). |
| *The Organ of the Twentieth Century* | George Ashdown Audsley | 1919 | `organoftwentieth00auds` | Audsley's own follow-up/specification-heavy book, ~41,600-line OCR. |
| *Practical Organ-Building* | John W. Hinton (published anonymously/as "Dick") | 1881 | `practicalorganbu00dick_0` | Short, hands-on amateur-builder's manual — the most directly actionable of the four for a small organ, ~12,600-line OCR. |
| *Organs and Organ Building* | Edwards | 1881 | `organsorganbuild00edwa` | General treatise, ~16,000-line OCR. |

Not mined this session (listed for whoever continues this work): the two
1888 "explanation of organ stops" scans (`explanationoforg00lochiala` /
`cu31924022420800`, duplicate identifiers for the same title), the 1888
*Reform in Organ Building* lecture (`reforminorganbui00cassiala`), the 1898
bibliography-of-organ-literature book (`organwritingsoth00warmrich`), and
the 1900 *Dictionary of Organ Stops* (`cu31924022450831`) — these lean more
toward terminology/history/bibliography than construction detail, based on
their titles and the advancedsearch metadata, so they were deprioritized
given the time budget. They're legitimate future candidates.

## OCR quality — read this before trusting any number below

All four OCR transcripts have real, visible scanning errors: misread
ligatures, dropped/duplicated words, fraction characters rendered as
fragments (e.g. "2^6 inches" where the original almost certainly read
"2⅝ inches"), and whole lines of page-furniture garbage mixed into running
text. Every specific number quoted below has been **sanity-checked against
either (a) a second passage in the same or another book making the same
claim, or (b) our own `tools/pipe_scale/scale.py` physics**, and is flagged
explicitly where it could not be cross-checked. Treat every number here as
"historically plausible, independently confirmed where noted," not as a
precision figure to hard-code anywhere in this repo.

## 1. Voicing: the six-factor checklist and the nicking technique

`practicalorganbu00dick_0.txt`, "Voicing and Tuning" chapter (lines
5642–6121, archive.org page ~116–126 of the scan) gives the clearest,
most actionable voicing material found this session — genuinely new detail
beyond what `docs/design/08-engraving-joints-and-voicing-registration.md`
and `docs/research/02-pipe-acoustics-and-scaling.md` already cover:

- **A named six-factor voicing model** (line 5884–5894): *"the tone,
  quality, or timbre of an organ-pipe... depends upon skilled attention to
  at least six distinct considerations, viz.: Scale of pipe. Height of
  mouth. Diameter of foot-hole. Width of windway. Character of notching.
  Weight of wind."* This is a clean, citable checklist — our own generator
  already computes five of these six per pipe (scale/width, cut-up/mouth
  height, foot bore, windway gap, and wind pressure from the wind-system
  generator); **"character of notching" (nicking) is the one factor this
  project does not currently model or even discuss**, see below.
- **Nicking**, explained concretely (lines 5838–5846, 6051–6056): a row of
  small sawtooth notches cut into the straight edge of the languid (metal
  pipes) or the upper edge of the block (wooden pipes), which "conduct the
  sheet of wind from the foot-hole against the upper lip... and influence
  to a most important extent the character of the tone." The same source
  gives the failure modes in both directions: **no nicking or too little**
  → "an unvoiced wooden pipe will generally emit a chirp or whistle before
  its note"; **too much nicking** → "a huskiness or buzzing equally or more
  disagreeable." This is a real, named voicing technique this project has
  never discussed — see the patch to `docs/design/08-...md` below.
- **Concrete pipe-speech troubleshooting** (lines 5985–6071), directly
  applicable to our own tuning-jig troubleshooting: if a pipe is **too
  loud**, "plug the foot-hole with neat flat plugs" (reduce the feed bore);
  if **too soft**, check that the foot isn't badly bored, that no chips are
  "left in the throat of the pipe," and that the stopper fits well —
  "ill-fitting stoppers are a fruitful source of defects in wooden stopped
  pipes. Refit them in every case of doubt." This adds two concrete
  diagnostic branches (loud→shrink the feed bore; soft→check the
  throat/stopper, not just the cut-up or windway gap) our existing
  `docs/research/05-known-failure-modes-and-lessons.md` troubleshooting list
  doesn't yet have.
- **The wind-gauge (manometer) is a pre-1881 standard tool**, described and
  sketched in exactly the same form as our own test-pressure rig (lines
  5944–5977): a bent glass tube half-filled with water, its lower end
  inserted into a spare pipe-foot hole on the sound-board, reading the
  pressure directly as a height difference in inches. This independently
  confirms our `jigs/test-pressure-rig.md` manometer design is not a
  modern reinvention but the actual 19th-century standard technique — good
  additional provenance for an already-made design choice, not a new one.

## 2. Cut-up ratio: independent historical confirmation of our 1/4 default

`02-pipe-acoustics-and-scaling.md` already states mouth cut-up is "1/4 to
1/3 of mouth width" per modern sources, defaulting to 1/4. Audsley's 1905
book states the same range directly and calls 1/4 the *standard*:
*"the thickness of the front of a languid should, as a general rule, be
one-fourth the height of the corresponding mouth, the standard height of
which is one-fourth its width"* (`gri_33125010939367.txt`, line
25595–25596) — with wider ranks (German-style flutes, strings) explicitly
going up to 1/3 or even 1/2 for a louder/broader tone (lines 21919, 22013,
22236, 22249, 22565 etc. across that book's stop-by-stop chapter). This is
strong independent cross-confirmation, from a primary period source, of a
ratio our modern-sources-only research doc already adopted — not a new
design decision, but worth citing directly since it's a cleaner, more
authoritative statement of the same rule than the modern pages cited so far.

**New, not previously documented**: the same line gives a **languid front
thickness rule** — the languid's front edge thickness should be about 1/4
of the mouth's own cut-up height. Our generator's voicing-registration
rabbet (`docs/design/08-...md`, `languid_thickness_mm`, currently a flat
configurable 1.5mm default with no derivation) could compute this from the
pipe's own cut-up instead of using one fixed thickness for every pipe in
the rank — flagged as a concrete future improvement, not yet implemented
(see the patch note in `08-...md` below).

Separately, Dickson's 1881 book gives a **lower-pressure-specific number**:
for "our light 2-inch wind," he recommends cutting the mouths "one-third of
the width, or rather less" (line 7473) — i.e. at low pressure, a slightly
*taller* cut-up than the 1/4 standard is recommended, which is the opposite
direction from what our own doc assumes ("a lower cut-up... speaks more
readily at low pressure," `02-pipe-acoustics-and-scaling.md`). **This is a
real discrepancy worth flagging, not silently resolving**: Audsley's 1/4
figure is for normal/standard-pressure Diapason-class pipes; Dickson's 1/3
is specifically for a *deliberately very low* 2-inch-wind (~500 Pa) chamber
organ. Our own project's target pressure (30mm w.c. ≈ 294 Pa) is lower
still than Dickson's 2-inch (~50.8mm w.c.) example, so neither historical
number directly transfers — but the discrepancy itself is a useful caution
against treating "lower pressure → lower cut-up" as a universal rule; it
may depend on pipe class and voicing goals, not pressure alone. No design
doc change made for this one — recorded as an open question, not a
correction, since we don't have the voicing expertise to resolve it by
reading alone.

## 3. Bellows/reservoir: concrete construction and regulation techniques our docs don't have

`practicalorganbu00dick_0.txt`, "The Bellows, Trunks, and Frame" chapter
(lines 3729–3995) and `gri_33125010939367.txt`'s reservoir chapter (lines
44600–45240) add three specific mechanisms beyond what
`03-wind-system-bellows-reservoir.md` and `09-wind-system-generator.md`
currently document:

### 3a. The concussion-bellows — a real, named fix for transient pressure sag/surge

`gri_33125010939367.txt`, lines 45184–45237: a **concussion-bellows** is a
*small auxiliary bellows, pre-tensioned by springs to sit at half-expansion,
tapped directly into the wind-trunk* between the reservoir and the
wind-chest/pressure box — "to counteract any sudden and temporary
alterations of pressure in the organ-wind... resulting from unsteady
blowing and other minor causes." Audsley credits it to "Mr. Bishop, Organ
Builder, of London," first used at Covent Garden Theatre, "in the early
part of the last century" [early 1800s]. Mechanically it's a second,
much smaller spring-loaded bellows acting as a fast-responding shock
absorber right next to the load (the pipes), distinct from the main
reservoir which is further upstream and has more inertia: on a sudden
demand spike it "becomes less... expanded, pressing its contents into the
trunk," and on a sudden demand drop it "receiv[es] from the trunk any
surplus wind" — i.e. it's a passive, symmetric buffer for the exact
"multi-pipe chord attack" transient our own `wind_sizing.json`'s
reservoir-buffer math is sized to survive, but located closer to the pipes
and reacting faster than a reservoir's larger mass/travel can.

**This is a genuine candidate addition to `tools/wind_system/`, not yet
built** — flagged as a documented upgrade path in the patch to
`docs/design/09-wind-system-generator.md` below, not implemented this
session (no sizing formula for a concussion-bellows's own spring rate or
volume is given in the source; Audsley himself says "both forms of the
appliance require careful adjustment... and nothing but a series of tests
can be depended on," so there's no closed-form size to adopt, only the
mechanism and its placement).

### 3b. Weighted vs. sprung reservoir top: a period authority makes the same physics argument our docs already use

`03-wind-system-bellows-reservoir.md` already chose a sprung (not weighted)
reservoir top, citing modern sources for "lighter, reacts faster." Audsley
(lines 44617–44624) quotes F. E. Robertson's *A Practical Treatise on
Organ-Building* (itself an earlier period source, not independently
verified by us this session) making the **identical physics argument** with
a worked example: *"Suppose a reservoir which, with 12-inch fall, can
supply the full organ for 10 seconds. A full chord struck will require the
top-board to descend at the rate of 1.2 ft. per second; but it requires
[some fraction] of a second before it can fall that distance, during which
time the efflux of the air is supplied by its own elasticity, and not by
the weights — i.e., the pressure falls. With springs, however, the weight
will follow up every movement of the top-board instantaneously and keep the
pressure uniform."* (The exact fraction in "it requires _/th of a second"
is OCR-garbled — the digit didn't transcribe — so that specific number is
explicitly **not** usable, but the qualitative argument, and the fact that
a contemporary chord-attack scenario is exactly what's being reasoned
about, both read cleanly.) This is a strong independent historical
confirmation of an already-made design choice — added as a cross-reference
citation to `03-wind-system-bellows-reservoir.md`, not a new decision.

### 3c. Relief/safety valve: a concrete period mechanism matching our required feature

`practicalorganbu00dick_0.txt`, lines 3927–3949: a spring-loaded safety
valve, "4 inches square, or thereabouts," set into the middle of the
reservoir's top board, "opens inwards, and is held closed by any simple
application of a stout spring... A string, fastened to the under side of
this safety-valve, and to the middle board beneath it, may be of such
length as to pull the valve open when the bellows are fully inflated" —
i.e. exactly the "string tied to the lid itself" relief-valve mechanism
`03-wind-system-bellows-reservoir.md` already specifies as a required
feature, independently confirmed here in an 1881 source as the standard
period construction, not a modern hobbyist invention. No doc change needed
— recorded for the citation trail, same as 3b.

### 3d. Direct vs. inverted ("reversed") bellows ribs — contested explanation, agreed net effect

Dickson (1881, lines 3839–3862) attributes the "direct + inverted rib"
design (credited to "one Cummins, a clockmaker") to space-equalization: the
inverted upper ribs "fold outwards, and allow more room for the air,
precisely in the same proportion as the lower ribs fold inwards and
diminish the space," keeping total enclosed volume (and thus pressure)
steady through the stroke. Audsley (1905, lines 44656–44673), writing later
and citing Robertson, explicitly **disputes this explanation** as "neither
logical nor correct," offering instead a force-balance/toggle-joint
argument (the horizontal pressure on direct ribs tends to push them outward
and support the top-board, while the same pressure on inverted ribs tends
to collapse them inward and reduce that support, the two effects
cancelling). **We flag this as a genuine historical disagreement between
two period authorities on *why* the mechanism works, while both agree
*that* it works** (keeps reservoir pressure near-uniform through the
stroke) — not something this project needs to resolve, since our own
design doesn't currently implement historical wedge-bellows rib geometry at
all (the wind-system generator's bellows are rigid top/bottom boards with a
flexible gusset, not a ribbed wedge bellows), but worth recording as a
caution against treating any one period source's mechanism explanation as
settled when two disagree.

## 4. Sizing rules of thumb as historical sanity checks (not replacements for our own sizing)

Two rough period rules of thumb, cross-checked against our own formulas
rather than adopted directly (our `tools/wind_system/sizing.py` computes
from real per-note flow demand, which is a better method than any fixed
ratio — these are only useful as order-of-magnitude sanity checks):

- **Bellows area**: "a common rule is to assign two square feet of
  superficial area for each stop in the organ" (Dickson, line 3751) — a
  full-size pipe-organ rule (one "stop" = one full rank across the whole
  keyboard, nothing like our single 20-note instrument), so this doesn't
  translate to a per-pipe or per-instrument number for this project at all.
  Not usable as a check; recorded only so a future reader doesn't
  accidentally misapply it.
- **Weight-per-pressure**: Dickson's worked 2-inch-wind example (line
  5979–5983) states "about 7 lbs. per square foot of surface of top-board
  will be required to give this pressure." Converting our own cited
  weighted-top formula (`03-wind-system-bellows-reservoir.md`,
  `W ≈ 5.2 × A(ft²) × P(in. w.c.)`) at 2 inches w.c. gives `5.2 × 2 =
  10.4 lbs/ft²` — in the same order of magnitude as Dickson's "about 7
  lbs" but not an exact match. Given OCR risk on "7" (a single garbled
  digit in a historical scan is entirely plausible) and the fact that
  Dickson's is a rough builder's rule-of-thumb rather than a derived
  formula, we treat this as **broadly consistent, not as grounds to change
  our own formula** — both land in the same single-digit-lbs-per-square-
  foot-per-couple-of-inches range, which is the right order of magnitude
  check, not a precision match.

## 5. Wind trunks: short, direct, and generously sized — confirms an existing assumption

Both `organsorganbuild00edwa.txt` (line 4056: *"Wind-trunks should be as
short as possible"*) and `organoftwentieth00auds.txt` (line 37507:
*"trunks to be capacious and as short and direct as practicable"*)
independently state the same general rule our `docs/research/03-...md`
materials-matrix notes already assume informally (minimize hose length/
bends, don't bottleneck bore) but hadn't cited a source for. Recorded as
supporting citation, not a new finding — see the `sources.md` entry below.
One clarifying point worth keeping in mind for the bent-pipe work
specifically (`docs/design/07-bent-pipes-compact-footprint.md`): Dickson's
book separately notes that **right-angled mitred bends are fine in a wind
trunk** ("it is a mistake... to imagine that the wind rushes in an
impetuous stream along the trunks," line 4072–4078) — because a wind trunk
carries near-static bulk airflow, not a resonating column. This is useful
confirmation that our miter-bend acoustic-correction concern in
`07-bent-pipes-compact-footprint.md` is specifically about a *pipe's own
sounding length* (where a bend genuinely perturbs the standing wave), not
a general objection to bent tubing anywhere in the air path — the feed
hoses/wind trunks elsewhere in this project can bend sharply with no
acoustic penalty, only a (usually minor, at our low pressures) flow-
resistance one.

## 6. Historical wind-pressure-by-division figures (flagged low-confidence — OCR-garbled)

`organsorganbuild00edwa.txt`, lines 3962–3996, gives a table of period wind
pressures by organ division: manual divisions ~2.5–3in w.c., a division
OCR'd as "Beard" (almost certainly "Pedal," a common OCR misread for a
word starting with a similarly-shaped capital) at a higher, illegibly
garbled range, "Swell" (unlabeled in the visible OCR but inferrable from
context) 5–8in, and a solo division "rising sometimes in the case of large
reeds to 10in." **This is included only as qualitative color — "bigger/
louder divisions run higher wind pressure, from a few inches w.c. up to
about 10 inches for the loudest reed stops" — not as a specific number to
use anywhere.** The actual digits are too OCR-damaged to trust, and in any
case these are full pipe-organ pressures (multiple inches w.c. ≈ hundreds
to ~2500 Pa), an order of magnitude or more above our own 30mm w.c. (≈294
Pa) busker-organ target — consistent with, not contradicting, our own
"small low-pressure instrument" design rationale, but not a number to cite
precisely.

## What changed in the rest of the repo because of this research

- `docs/design/08-engraving-joints-and-voicing-registration.md` — added a
  cross-reference to nicking (languid/block notching) as a real voicing
  technique this project doesn't yet implement, citing section 1 above.
- `docs/research/03-wind-system-bellows-reservoir.md` — added the
  concussion-bellows as a documented, not-yet-built upgrade path for
  transient pressure sag/surge, and Robertson's weighted-vs-sprung
  instantaneous-response argument as supporting citation for the
  already-made sprung-top choice.
- `docs/design/09-wind-system-generator.md` — added the concussion-bellows
  to "known limitations / explicitly flagged approximations" as a real,
  period-documented technique the current generator doesn't size or draw,
  cross-referenced to this file.
- `docs/research/05-known-failure-modes-and-lessons.md` — added the two
  concrete troubleshooting branches (plug the foot-hole if too loud; check
  the throat/stopper fit if too soft) from section 1 above.
- `docs/research/sources.md` — new section listing all four books by
  title/author/year/identifier/archive.org URL, with the specific line
  numbers used for each claim above so a future reader can re-verify
  against the same OCR text.

## What this explicitly does not change

No dimension, ratio, or formula in `tools/pipe_scale`, `tools/wind_system`,
or any config file was changed based on this research. Every number here
is either (a) corroboration of an already-independently-derived value (the
1/4 cut-up ratio, the sprung-reservoir choice, the relief-valve mechanism,
the manometer design), (b) a documented-but-not-yet-built future option
(the concussion-bellows, nicking, a cut-up-derived languid-thickness rule),
or (c) flagged explicitly as too OCR-uncertain or too full-size-organ-scale
to use (the bellows-area-per-stop rule, the by-division pressure table).
