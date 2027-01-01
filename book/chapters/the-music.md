# The Music

A barrel organ isn't an instrument you play live — it's an instrument
that plays a stored program. This chapter covers how that program is
actually built, punched, and wound, using `tools/program_reader` — the
test-roll generator, the manual punch template, and the parametric spool
and storage box — plus the public-domain accompaniment catalog this
project has actually transcribed and verified.

## Choosing a program medium

As introduced in *How a Barrel Organ Speaks*, every reader in this
instrument family — pinned barrel, punched fan-folded book, paper or
plastic roll, MIDI file — shares the same underlying structure: a durable
program drives a simple reader, which opens and closes the same air path
to the same pipes. This project's base kit uses a pinned barrel for
simplicity; the program-reader design keeps every alternative swappable
without touching the wind system, the pipes, or the case.

### Rolls, and the length problem

A continuous paper or plastic roll is the traditional choice for anything
past a very short tune, but it runs into a real, physical constraint:
every roll-feed vinyl cutter surveyed for this project specs a maximum
per-load feed length, clustering around 1–1.8 meters, with most requiring
re-threading past that. A tune longer than about a meter or two on any
desktop cutter means either splicing cut sections together — exactly how
a real published hobbyist build (Ian Dickinson's laser-cut 20-note busker
organ) handled a laser bed narrower than a full roll — or reloading the
cutter partway through. Not a dealbreaker, but worth planning for.

### The accordion-fold alternative

Large fairground and dance organs historically solved this with a
fan-folded punched book instead of a continuous roll: ordinary
letter/A4-sized cardstock sheets, glued end to end and folded
accordion-style, read the same way a roll is read but stored as a compact
stack. This sidesteps the length problem entirely — every sheet is a
normal printer/cutter size, and a longer tune is just more folded sheets,
not more roll length. The only real design requirement is smooth, rounded
fold edges at the tracker-bar throat so a fold doesn't snag going through
in either direction.

### The seal that actually matters

A genuinely common beginner worry — "won't air leak out where the paper
enters the pressure box?" — turns out to already be solved, just not
obviously. Player-piano tracker-bar design makes the point directly: the
seal that matters is inside the valve mechanism itself (the pouch or
valve under each tracker hole), not the fit between the paper and the
tracker-bar comb. A small, continuous air loss at that sliding interface
is normal and already accounted for in how these instruments are sized —
attempting to fully seal a moving paper feed is both unnecessary and a
known source of jamming. The tracker-bar throat only needs a smooth,
slightly recessed track and close-but-not-pinching clearance to the
paper's actual thickness — the same requirement whether the program
medium is a continuous roll or a folded booklet.

![A roll wound on a spool, reading across a tracker bar](../images/fig-roll-and-spool.png)

## Roll geometry and the real generator

`tools/program_reader/roll.py` makes every roll dimension — width, hole
diameter, margin, track spacing, the along-roll step — a configuration
field, not a hardcoded constant. The project's default preset (140mm
roll width, 4mm holes) is sourced from a single, freely published
technical note (a gamma/layout text file posted by hobbyist Wallace
Venable, commenting "Layout uses a 140 mm wide roll with 4 mm holes"),
**not** from the paid John Smith plan set — and, consistent with this
project's IP policy throughout, the generator does not reproduce that
plan set's actual tracker-bar hole-position table. Track positions are
computed fresh, evenly spaced across whatever roll width is configured,
for whatever note list the configuration specifies.

A built-in check warns if adjacent tracks would sit closer than the hole
diameter plus a minimum gap — flagging a roll that's too narrow for its
note count before cutting, not after discovering torn-together holes.

### The standardized test roll

Before punching any real tune, the generator can produce a minimal test
program: every configured note once, in pitch order, plus a few
generically chosen two- and three-note chords, exercising the
multi-note pressure check described in *Tuning and Verification*. This
is driven from the exact same note-list configuration as the pipes
themselves — one more consumer of a single source of truth, directly
answering a documented real failure mode in this instrument family: a
roll-punch indexing plate built to different hole spacing than the
organ's own tracker bar, because the two were drawn by hand and
independently, with no shared source of truth to keep them from
drifting apart.

### The manual punch template

The accessible tier needs no special tooling beyond a standard paper or
leather hole punch: the generator produces a printed template — a ruler
down one edge, plus a crosshair at every hole's exact position and its
note name — and a builder aligns the punch by eye against the printed
sheet. The template *is* the generated file; there is no separate
physical jig to build. A future, explicitly deferred add-on (a
stepper-driven feed with a solenoid-fired punch) would read the same
hole-pattern file for a full-length roll without hand-aligning every
hole — recorded as a real future sub-project, not part of the
fool-proof base kit.

## Spool and box: generated, not just sourced

A commercial roll purchase bundles a wound spool and a storage box along
with the music; this project's generator produces plans for both, so a
builder isn't stuck sourcing a proprietary spool just to play music they
arranged themselves. The spool's two end discs and core dowel size from
the standard rolled-stock area relationship (the wound roll's outer
diameter follows directly from its length and material thickness, general
geometry with nothing organ-specific about it), and the core diameter is
checked against the chosen roll material's own minimum bend radius rather
than picked because it "looks right." The storage box sizes to the wound
roll's actual diameter, using the same finger-joint or straight-cut choice
as every other generated part, and both the spool end disc and the box
lid carry an engraved title, duration, and note-count/scale label — the
same shelf-labeling problem a collection of commercial rolls already
solves, worth solving the same way for a self-made roll.

## A real example tune, start to finish

"Twinkle, Twinkle, Little Star" — known in its original French as "Ah!
vous dirai-je, maman" — is this project's first fully generated example,
end to end. Its public-domain status is verified, not assumed: the
melody was first published without words in 1761 in a French
instrumental collection, its composer unidentified, and Mozart's famous
variations (c. 1780–82) are confirmed to be variations *on* an existing
folk tune, not its origin — more than 260 years past any possible
copyright term in any jurisdiction, with no identifiable author to begin
with. The note sequence itself is this project's own transcription of the
tune's well-known scale-degree pattern, kept in C major on natural notes
only so it fits the standard 20-note example configuration with zero
accidentals — not copied from any one modern edition's typeset
arrangement, since an *arrangement* of a public-domain tune can carry its
own separate copyright even when the tune's age can't. The result: 42
notes, 28.8 seconds at 100 beats per minute, generating cleanly against
both the cardboard and laser-plywood example configurations with no
track-spacing or hole-overlap warnings.

## A real, honestly incomplete accompaniment catalog

This project maintains a catalog of 22 real public-domain carnival,
circus, march, waltz, and folk tunes, each with its title, composer,
year, source, and explicit public-domain basis checked against either a
Mutopia Project piece page or a reliable secondary history source — not
invented or assumed. Of those 22, **15 have an actual transcription**: 6
were parsed programmatically from real downloaded Mutopia Project MIDI
files (The Entertainer, Maple Leaf Rag, The Stars and Stripes Forever,
The Liberty Bell March, The Washington Post, and The Blue Danube Waltz's
main theme), and 8 are this project's own manual transcriptions of
well-known folk and traditional melodies' scale-degree patterns
(Yankee Doodle, Oh! Susanna, Camptown Races, Pop Goes the Weasel, Frère
Jacques, London Bridge, Mary Had a Little Lamb, When the Saints Go
Marching In), plus Twinkle Twinkle itself. **The other 7 catalogued
tunes** — Turkey in the Straw, Entrance of the Gladiators, Over the
Waves, the Offenbach Can-Can, Old MacDonald Had a Farm, Row Row Row Your
Boat, and Skip to My Lou — have a verified public-domain basis recorded
in the catalog but **no transcription yet**, and are honestly flagged as
such rather than padded with guessed notes.

## Preview before you cut

Punching a real roll, or sending a vinyl cutter a multi-meter job, should
never be the first time anyone hears the arrangement. A single-pipe
in-browser generator already lets a builder regenerate one pipe's cuttable
SVG live while changing note, material, and joint inputs, with the
physics and panel layout ported faithfully from the same Python formulas
this book's other chapters describe — verified this way in a real
browser, with JS-computed values cross-checked against the Python CLI's
own output for the same note. A **full tune/roll preview player** — which
would synthesize an entire arrangement in-browser using each pipe's real
computed frequency, not just one pipe at a time on click — is designed
but **not yet built**; likewise, a complete **website roll composer**
(pick public-domain songs, watch the running length against a roll's
physical budget, preview the whole arrangement, then generate the punch
file and matching spool/box together) is fully designed but not yet
implemented. Both are recorded as the natural next step once the
single-pipe preview pattern already working in the browser is extended
to a full sequence.

## What's real here, and what's still a catalog entry waiting on work

- **Real and run**: the test-roll generator, the manual punch template,
  the spool and box generator, and one complete example tune, all
  verified against the project's own unit tests and by hand-inspecting
  generated SVG output.
- **Real but incomplete**: the accompaniment catalog's public-domain
  research (22 tunes, fully sourced) outpaces its transcription work (15
  of 22 actually playable).
- **Designed, not built**: the in-browser full-arrangement preview player
  and the website roll composer. Neither exists as working software yet.
- **Out of scope for the base kit**: a semi-automated hole-punch device,
  a curated multi-tune library beyond the 15 transcribed tunes, and real
  three-dimensional spool/core geometry (today's spool and core parts are
  flat cut patterns, not solid models) — all recorded as real future
  sub-projects, not abandoned ideas.
