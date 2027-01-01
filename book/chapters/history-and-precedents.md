# History and Precedents

## The paid-plans problem

This book exists because of a bad purchase. The Barrelwright project's
author paid real money for a commercial set of plans for a small hand-
cranked organ — the "John Smith Basic 20-Note" design, sold for years
through hobby outlets — and found them unbuildable as received: mixed
metric and imperial dimensions on the same sheet, some measurements drawn
freehand rather than drafted, and several steps left as "cut to fit," a
phrase that means something different to every builder who reads it.

That experience turns out to be common, not unlucky. A trawl through
public builder commentary — Mechanical Music Digest's mailing-list
archives, the Carousel Organ Association of America's (COAA) member
journal, the Busker Organ Forum — finds the same complaints recorded by
independent builders across more than two decades: one 2001 reviewer
called the plans "a fraud" over how undocumented the key steps were;
another needed to e-mail the original designer just to resolve an
ambiguous dimension. Even the designer himself, replying to a builder's
question on Mechanical Music Digest in 2001, admitted only two
measurements in the whole organ actually mattered — the windway air-slit
and the mouth's cut-up height — and that "everything else is made to fit
as you go along."[^smith2001] That is a remarkably honest thing for a
plan-seller to say, and it is also exactly the design flaw this book's
project is built to close: if only two numbers are load-bearing, a good
plan set should say so and compute the rest, not leave a first-time
builder guessing at all of them equally.

So the project took a different path on purpose. Every pipe dimension in
this book traces back to a real acoustics formula, run by a tested
generator, from one configuration file — never a freehand drawing, never
"cut to fit." Where a number genuinely is a judgment call (an approximation
pending real-world verification), this book says so plainly next to the
number, the same standard the project's own internal documentation holds
itself to. Nothing here derives from, traces, or reproduces any dimension
from that paid plan set, or any other paid plan set — see Appendix:
Further Reading for the complete, publicly verifiable source trail.

## What a barrel organ actually is, historically

A **barrel organ** plays a fixed, mechanically stored program — originally
a wooden barrel set with pins and staples, read by levers that open and
close air valves as the barrel turns — driving a rank of pipes through a
hand-cranked wind supply. It is one member of a much larger family of
automatic musical instruments that all share the same underlying idea:
**a durable, re-readable program drives a simple reader, which drives the
sound-making mechanism.** The differences between family members are only
in the program medium and the reader that interprets it:

| Medium | Reader | Example |
|---|---|---|
| Pinned wooden barrel | pins lift levers as the barrel turns | classic barrel organ, cylinder music box |
| Punched fan-folded book | fingers through holes open valves | large fairground and dance organs |
| Paper roll | a tracker bar reads the roll as a valve | player piano; small hobby organs |
| MIDI file | a microcontroller fires solenoid valves | modern electronic retrofits |

This project's base kit deliberately uses the simplest member of that
family — a pinned barrel, no electronics at all — while keeping the wind
path and pipe rack identical regardless of which program reader eventually
drives them. A later, optional stage swaps the barrel for a microcontroller
and a bank of solenoid valves without touching the pipes, the bellows, or
the case, because every reader in the table above ultimately just needs to
open and close the same air path to the same pipes. See
*How a Barrel Organ Speaks* and *The Music* for how that swap actually
works.

![A roll wound on a spool reading across a tracker bar](../images/fig-roll-and-spool.png)

## Church organs: the same pipe, at a larger scale

A barrel organ's pipes are not a simplified toy version of a church organ's
— they are the same flue-pipe acoustics (an edge tone exciting a resonant
air column) and the same weighted- or sprung-reservoir principle for
smoothing wind pressure, just built smaller and fed by a crank instead of
bellows-pumpers or an electric blower. The acoustics research behind this
project's own pipe-scaling tool draws directly on public, academic
descriptions of how a church organ's flue pipes work — not on anyone's
commercial plan set — because that physics was never proprietary to begin
with. See *How a Barrel Organ Speaks* for the plain-language version and
*The Pipes* for the formulas themselves.

## Cuckoo clocks: proof the wind system scales down cleanly

It's worth pausing on an instrument nobody thinks of as a pipe organ: the
cuckoo clock. A cuckoo clock's bellows are two small wedge-shaped bellows,
pumped by cams on the clock's own movement (a mechanical "crank," just
driven by a falling weight instead of a hand), each feeding one small flue
whistle tuned a minor third apart, at very low pressure and flow. That
arrangement has worked reliably and cheaply, at toy scale, for roughly two
hundred years. It's the strongest evidence available that this project's
compact, low-pressure wind-system target is not optimistic — if anything,
a busker organ's bellows and reservoir are larger *per pipe* than a cuckoo
clock's, leaving real margin rather than none.

## The self-playing-organ family and the conductor-figure question

Fairground and dance organs with a moving conductor figure, a xylophone, a
triangle, or a bass drum drive every one of those extras off the same
barrel or roll program that plays the pipes — just with extra pin tracks
or tracker-bar channels feeding a striker instead of a pipe valve.
Mechanically this is *additive*, not a redesign, which is exactly why this
project records percussion and a conductor figure as a documented future
stage rather than building them into the required base kit: the fool-proof
core shouldn't inherit their part count and timing-alignment complexity
before the organ itself even plays cleanly.

The same logic applies to a church organ's **stop-pull rank selector** — a
slider that silences one group of pipes without touching the wind supply
or the program. It's a small, well-scoped addition once a pressure box
exists, recorded as the first candidate upgrade after the base kit works.

## What this project actually draws from — and what it doesn't

To be specific about the line this book and the project behind it hold:

- **Note count and note layout are configurable**, driven by this
  project's own acoustics-based pipe scaling, not a copied scale table.
  The de-facto standard 20-note layout used by small hobbyist organs since
  the mid-20th century (often credited to builders named Carl Frei, Raffin,
  and Stuber) is a historical fact about the instrument family, and this
  project's example configuration uses that same note range for
  compatibility — but the pipe *dimensions* for those notes come from
  physics, not from any plan.
- **Every part has at least a cardboard-and-tape path and a machine-shop
  path**, chosen per part rather than per whole instrument — see
  *Materials and Tiers*.
- **Every build stage has its own test jig**, so a pipe can be voiced and
  a bellows pressure-tested long before the whole organ exists — see
  *Tuning and Verification*.
- **Pipes insert and remove without disturbing their neighbors** — this
  project's own answer to a widely reported complaint that glued-in pipe
  racks make re-tuning destructive.
- A real, published hobbyist build log (Ian Dickinson's laser-cut 20-note
  busker organ, built at Nottinghack for EMF Camp 2018) independently
  confirms that this instrument family digitizes cleanly to a
  config-to-laser-cutter pipeline, and that a laser bed narrower than a
  full roll is a solvable tiling problem, not a dead end — general
  confirmation of an approach this project arrived at independently.

Everything that follows in this book — the acoustics, the wind system, the
drivetrain, the case, the music — traces back to either first-principles
physics, freely published academic or educational sources, genuinely
public-domain 19th- and early-20th-century organ-building literature, or
this project's own tested generator code. None of it traces back to a
paid plan set. Where the project's own docs flag something as unverified —
an approximation awaiting a physical prototype — this book repeats that
flag rather than quietly dropping it, because a builder deserves to know
which numbers are proven and which are still a reasonable guess.

[^smith2001]: John Smith, reply posted to *Mechanical Music Digest*,
2001-07-19 — see Appendix: Further Reading for the full citation.
