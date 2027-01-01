# Appendix: Scales and Note Layouts

## The standard Busker 20-note scale

![A roll's hole pattern reflects the tracker's 20-note layout](../images/fig-roll-and-spool.svg)

The de-facto standard note layout for small hobbyist and busker crank
organs since the mid-20th century, often associated with builders named
Carl Frei, Raffin, and Stuber, spans roughly two and a third octaves from
A3 to F6:

```
A3, B3, C4, D4, E4, F4, G4, A4, B4, C5,
D5, E5, F5, G5, A5, B5, C6, D6, E6, F6
```

In MIDI note numbers, this project's own example configuration encodes
it exactly as:

```
57, 59, 60, 62, 64, 65, 67, 69, 71, 72,
74, 76, 77, 79, 81, 83, 84, 86, 88, 89
```

Look closely and a pattern jumps out: **every one of these 20 notes is a
natural note** — C, D, E, F, G, A, or B, repeated across the register with
no sharps or flats at all. Seven pitch classes, three full cycles through
most of them, spanning just over two octaves. This is a real, historical
fact about the instrument family, independent of any specific plan set,
and this project's default configuration uses the same 20-note range
specifically for roll and tracker-hardware compatibility with existing
organs and commercially available rolls built to that layout — while
keeping the note list itself fully configurable, since every pipe's
actual dimensions still come from this project's own scaling formulas,
never from a copied scale table.

## Does the standard scale leave coverage on the table?

A real, run, and cited analysis asked exactly that question — not as a
thought experiment, but against real transcribed music. The method,
stated plainly so the numbers can be judged rather than just trusted:

1. **Melodic coverage** of a candidate 20-note set is the fraction of
   individual note events in a sample whose pitch class (note name,
   octave ignored — C3 and C6 both count as "C") is present in the
   candidate.
2. **Harmonic coverage** is the fraction of real chords in the sample
   where *every* tone's pitch class is in the candidate — a chord missing
   even one tone still can't sound right on a fixed-pitch instrument, so
   no partial credit is given.
3. The sample: 15 real tunes, 3,603 melodic note events, 3,667 real
   chords. Six pieces (two Scott Joplin rags, three John Philip Sousa
   marches, the main theme of Johann Strauss II's Blue Danube Waltz) came
   from real downloaded public-domain MIDI files, parsed programmatically
   — no note data entered or guessed by hand for those six. The other
   nine (well-known folk and traditional tunes, including this project's
   own Twinkle Twinkle example) are this project's own manual
   transcriptions of each melody's plain scale-degree pattern.

**Result**: the standard 20-note scale above covers **68.1% of melodic
note events and 44.9% of real chords** in that sample. A same-size
(20-note), same-register alternative, built by simply ranking the
sample's actual pitch-class frequencies and filling the same A3–F6
register with the most-used classes instead of the seven natural notes,
covers **75.2% melodic and 49.9% harmonic** — a real improvement
(+7.1 and +5.0 percentage points respectively), but a modest one, not a
dramatic one.

### Where the gap actually comes from

Ranking all twelve chromatic pitch classes by real weighted frequency
across the sample:

```
 C: 14.5%   G: 12.5%   F: 10.5%   D: 10.2%  A#: 10.1%
 E:  9.1%  D#:  8.3%   A:  7.9%  G#:  7.4%
 B:  3.4%  F#:  3.2%  C#:  2.9%
```

The standard scale's seven pitch classes capture six of the top nine
ranked classes — **A#/Bb and D#/Eb are the two most consequential gaps**,
driven almost entirely by the two Joplin rags (Maple Leaf Rag, written in
Ab major and Bb-heavy, scores a mere 37.9% melodic coverage on the
standard scale — the single worst score in the whole sample) and, to a
lesser extent, the marches' secondary-dominant chromaticism. This is not
a surprising result in hindsight: ragtime's harmonic language leans on
flatted and chromatic tones far more than the diatonic folk-tune half of
the sample, where every manually transcribed tune scores **100%** on the
standard scale, because those tunes really are plain diatonic major —
exactly what a seven-note diatonic scale was built to play. The aggregate
68.1%/44.9% numbers are pulled down specifically by the ragtime and march
repertoire, not by the historically matched folk-tune repertoire the
standard scale's diatonic design clearly targeted.

## Why not just switch to the optimized scale

This project already has a real, working value for standard-note-count
physical compatibility: a builder's organ can play commercially available
rolls and off-the-shelf tracker hardware built to the standard layout,
because the note count and register match exactly. Swapping the note
*set* — not adding more notes, but choosing *different* pitch classes
within the same 20 — breaks that compatibility outright: a roll punched
for the standard layout would have holes landing on tracker positions the
optimized instrument doesn't have pipes for, and vice versa. That is a
real, valuable, already-established feature of this project, not a
detail worth trading away for a seven-percentage-point melodic coverage
gain measured on one particular 15-tune sample.

**The recommendation, and it is offered only this way**: an optimized
scale belongs as a second, clearly labeled *alternative* configuration
(for example `config/examples/20-note-optimized-ragtime.json`, not yet
created as of this writing), sitting alongside the standard configuration
— never replacing it. A builder who specifically wants to play a lot of
Joplin-style ragtime, and doesn't care about roll or hardware
compatibility with standard 20-note instruments, gets a real, measured
option; everyone else keeps the default that plays existing rolls.

## Honest methodology limits

- **This is one reasonable, fully disclosed method, not the only possible
  one.** Different sampling, a different weighting scheme (equal per
  tune instead of equal per note event), or a different chord-detection
  tolerance would move the exact percentages. Nothing here is a universal
  musicological claim about nineteenth-century American or European
  popular music — it's a measurement on one specific 15-tune, 3,603-event,
  3,667-chord corpus.
- **Seven more catalogued tunes have no transcription yet** (see *The
  Music*) and are correctly excluded from every number above — a smaller
  honest sample beats a larger fake one.
- **See also**: the sibling Forgotten Staves project applied this exact
  same melodic/harmonic-coverage method to its own, much larger 39-piece
  transcribed corpus (51,898 note events, 12,264 chords) and got closely
  comparable aggregate numbers (68.06% melodic / 39.43% harmonic) — a
  useful independent cross-check of this methodology on a different
  sample. Full per-piece ranking and qualitative organ-arrangement
  scoring (echo/octave-jump motifs, held-chord/drone fraction, key-sig
  complexity, oom-pah bass fraction) at
  `forgotten-staves/docs/research/organ-suitability.md` in that repo.
- **The gain, on this sample, is real but modest**, concentrated almost
  entirely in the ragtime repertoire — the repertoire least historically
  associated with this instrument family's actual original use case
  (European barrel and street organs playing folk tunes, marches, and
  waltzes, which the standard scale already covers at 72–100%
  individually in this sample). A much larger gain, combined with poor
  folk/march/waltz coverage on the standard scale, would have been a much
  stronger case to revisit the default itself. That isn't what the data
  shows here.
