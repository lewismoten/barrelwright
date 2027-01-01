# Note-selection optimization: does the standard 20-note Busker scale
# leave melodic/harmonic coverage on the table?

A real, run, cited analysis -- not a thought experiment. Code:
`tools/note_optimization/analyze.py` (26 unit tests on the scoring logic
itself, `tools/note_optimization/tests/test_analyze.py`). Data: 15 real
public-domain tunes in `accompaniments/catalog.json` that actually have a
transcription (see below for exactly how each was obtained; 7 more
catalog entries are metadata-only with no transcription yet, and are
honestly excluded from the numbers here, not padded with guessed notes).

## tl;dr

On this specific sample, with this specific scoring method: the existing
default (Carl Frei/Raffin-style 20-note Busker scale, already shipped as
`config/examples/20-note-cardboard.json`'s `notes` list) covers
**68.1% of melodic note events and 44.9% of real chords** in the sample.
A same-size (20-note), same-register alternative scale built by simply
picking the most-frequent pitch classes in the sample instead covers
**75.2% melodic / 49.9% harmonic** -- a real but modest improvement
(+7.1 / +5.0 percentage points), not a dramatic one. **The recommendation
is to offer this (or any future better-optimized variant) as a clearly
labeled ALTERNATIVE `notes` config, never as a replacement for the
standard-compatible default** -- see "Why not just switch" below.

## The sample, honestly

| Tune | Source of the actual notes | Note events | Real chords used |
|---|---|---:|---:|
| The Entertainer (Joplin, 1902) | Real Mutopia MIDI, parsed with `mido` | 789 | yes |
| Maple Leaf Rag (Joplin, 1899) | Real Mutopia MIDI, parsed with `mido` | 762 | yes |
| The Stars and Stripes Forever (Sousa, 1896) | Real Mutopia MIDI, parsed with `mido` | 625 | yes |
| The Liberty Bell March (Sousa, 1893) | Real Mutopia MIDI, parsed with `mido` | 671 | yes |
| The Washington Post (Sousa, 1889) | Real Mutopia MIDI, parsed with `mido` | 460 | yes |
| The Blue Danube Waltz, main theme (Strauss II, 1867) | Real Mutopia MIDI, parsed with `mido` | 72 | yes |
| Twinkle Twinkle Little Star (anon., 1761) | This project's own manual transcription (prior session) | 40 | no (monophonic) |
| Yankee Doodle, Oh! Susanna, Camptown Races, Pop Goes the Weasel, Frère Jacques, London Bridge, Mary Had a Little Lamb, When the Saints Go Marching In | This project's own manual transcription of each well-known melody's scale-degree pattern (this session) | ~19 each | no (monophonic) |

**Total: 15 tunes, 3,603 melodic note events, 3,667 real chords.**
The 6 Mutopia pieces are the backbone of the chord/harmonic numbers (the
8 manually-transcribed folk tunes are single melodic lines, correctly
contributing 0 chords, not a fabricated guess at harmony). Full
provenance and the exact license/PD basis for every tune, manual or
MIDI-sourced, is in `accompaniments/catalog.json` and
`docs/research/sources.md`.

**7 more catalogued tunes (Turkey in the Straw, Entrance of the
Gladiators, Over the Waves, the Offenbach Can-Can, Old MacDonald Had a
Farm, Row Row Row Your Boat, Skip to My Lou, Old Folks at Home) have no
transcription yet** and are correctly excluded from every number in this
document -- a smaller honest sample beats a larger fake one, per this
project's own standing rule.

### Where the real chord data came from
The `tools/program_reader/tunes/*.json` files generated from the Mutopia
MIDI files intentionally keep only the top note of any simultaneous
cluster in the *melody* ("up") track -- correct for that file's actual
job (driving `tools/program_reader/roll.py`'s single-line roll/test
program), but it throws away the harmony. For this analysis specifically,
`analyze.py`'s `load_real_chords_from_midi()` goes back to the raw MIDI
files (kept in `accompaniments/source_midi/`, same 6 Mutopia pieces,
redistributed here under their stated licenses with attribution in
`accompaniments/catalog.json`) and combines **both hands'** note-on
events grouped by exact tick -- a real chord is a melody note sounding
over a left-hand interval/triad, not simultaneous notes within one hand
alone. 3,667 such chords were found across the 6 pieces.

## Method (so the numbers can be judged, not just trusted)

1. **Melodic coverage** of a candidate note set = fraction of individual
   note events in the sample whose *pitch class* (note name, octave
   ignored -- C3 and C6 both count as "C") is present in the candidate.
2. **Harmonic coverage** = fraction of the 3,667 real chords where
   *every* tone's pitch class is in the candidate -- a chord missing even
   one tone still can't sound right on a fixed-pitch instrument, so
   partial credit isn't given.
3. The **standard scale** is read directly from
   `config/examples/20-note-cardboard.json`'s `notes` field (not
   re-typed here, so this can't drift from the real shipped default):
   `[57, 59, 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84,
   86, 88, 89]` -- MIDI A3 to F6, **7 pitch classes (the diatonic/natural
   notes C D E F G A B), repeated across ~2.3 octaves, no accidentals at
   all**. This matches the historically documented Carl Frei/Raffin
   20-note Busker layout exactly (see
   `docs/design/01-configuration-model.md`,
   `docs/research/sources.md`'s Höffle citation).
4. The **"optimized" alternative** is the same size (20 notes) and the
   *same physical register* (A3-F6, so the pipe count and case size this
   project already designs around don't change) -- the only thing that
   changes is *which* pitch classes fill that register: rank all 12
   chromatic pitch classes by real weighted frequency across the sample,
   then fill the register with whole octave-cycles of the
   highest-ranked classes until 20 notes are reached (ties/overflow
   trimmed from the register's extremes, not cherry-picked -- see
   `build_optimized_scale()`'s docstring in `analyze.py`).
5. This is **one reasonable, fully disclosed method, not the only
   possible one**. Different sampling, weighting (equal-per-tune instead
   of equal-per-note-event), or chord-detection tick tolerance would move
   the exact percentages. Nothing here is a universal musicological
   claim about 19th-century American/European popular music -- it's a
   measurement on this specific 15-tune, 3,603-event, 3,667-chord corpus.

## What the pitch-class ranking actually shows

```
 C: 14.5%   G: 12.5%   F: 10.5%   D: 10.2%  A#: 10.1%
 E:  9.1%  D#:  8.3%   A:  7.9%  G#:  7.4%
 B:  3.4%  F#:  3.2%  C#:  2.9%
```

The standard scale's 7 pitch classes (C D E F G A B) capture 6 of the top
9 ranked classes -- **A#/Bb and D#/Eb (10.1% and 8.3% of all note
events) are the two most consequential gaps**, both driven almost
entirely by the two Joplin rags (Maple Leaf Rag is written in Ab major,
Bb-heavy; its 37.9% standard-scale melodic coverage is the single worst
score in the whole sample) and, to a lesser extent, the marches'
secondary-dominant chromaticism. This is not a surprising result in
hindsight -- ragtime's harmonic language leans on flatted/chromatic tones
far more than the diatonic folk-tune half of the sample (every manually
transcribed folk tune scored 100% on the standard scale, because those
tunes really are plain diatonic major, matching exactly what the Busker
scale was built to play). **The aggregate 68.1%/44.9% numbers are pulled
down specifically by the ragtime and march repertoire, not the
historically-matched folk-tune repertoire the Busker scale's 7-note
diatonic design clearly targeted.**

## Why not just switch to the optimized scale

This project already has a real, working value for standard-note-count
physical compatibility -- see the John Smith/Busker roll-format
discussion already recorded in `docs/design/05-program-readers-and-
roll-options.md` and `docs/research/sources.md` (the 140mm/4mm roll
preset, the whole point of which is a builder's organ can play
commercially-available rolls and off-the-shelf tracker hardware built to
that exact 20-note layout). Swapping the note *set* (not just adding more
notes, but choosing *different* pitch classes within the same 20) breaks
that compatibility outright: a roll/barrel punched for the standard
7-pitch-class layout would have holes landing on tracker positions the
optimized instrument doesn't have pipes for, and vice versa. That's a
real, valuable, already-established feature of this project (per the
task brief's own framing), not a detail to trade away for a
7-percentage-point melodic coverage gain on one particular 15-tune
sample.

**Recommendation: add the optimized scale as a second, clearly labeled
example config** (e.g. `config/examples/20-note-optimized-ragtime.json`,
not yet created this session -- tracked in `docs/progress.md`) with its
own disclosed methodology and corpus caveat printed right in the file's
comments/README, sitting *alongside* the standard
`20-note-cardboard.json`, never replacing it. A builder who specifically
wants to play a lot of Joplin-style ragtime (and doesn't care about
roll/hardware compatibility with standard 20-note Busker organs) gets a
real, measured option; everyone else keeps the default that plays
existing rolls.

## If the data had surprised us

It didn't, meaningfully -- the gain is real but modest (roughly +7
points melodic, +5 points harmonic), and it's concentrated in exactly the
repertoire (ragtime) that's least historically associated with the
Busker format's actual original use case (European barrel/street organs
playing folk tunes, marches, and waltzes, which the standard scale
already covers at 72-100% individually in this sample). Had the
optimized scale shown a 30+ point gain *and* the folk/march/waltz
repertoire coverage had also been poor on the standard scale, that would
have been a much stronger case to revisit the default itself rather than
just add an alternative -- it did not come out that way here.

## Reproducing this

```
python3 -m unittest tools.note_optimization.tests.test_analyze   # 26 tests, scoring logic only
python3 tools/note_optimization/analyze.py                        # the real numbers above
```

`mido` (pure-Python, MIT-licensed, optional dependency) is required only
for the harmonic/chord-tone numbers (`load_real_chords_from_midi`); if
it's not installed, melodic coverage is still computed from real data
and a plain warning is printed instead of silently zeroing out the
harmonic half.
