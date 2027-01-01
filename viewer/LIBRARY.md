# Library — book + accompaniment catalog

Standalone static page: `viewer/library.html` + `viewer/library.js`.

Lists every entry in `accompaniments/catalog.json`, links the book PDF,
and lets a visitor preview any tune that has a real transcription
(`tune_file` set) by playing its note sequence with simple WebAudio sine
tones — reusing `audio_preview.js`'s `playTone`, the same helper the 3D
viewer and tuner already use. This is a **melodic preview, not a barrel
organ simulation**: single monophonic sine line, no registers/percussion,
no instrument timbre — it's meant to let someone decide "is this tune
interesting" before downloading anything, not to represent what the
finished organ will actually sound like. The page says so.

Each transcribed entry now has a second button, "▶ Play full tune in 3D
viewer" — the full tune/roll preview player. It switches to the 3D Viewer
tab and plays the entire sequence with real inter-note timing, using each
note's REAL pipe frequency from the config currently loaded there
(`app.js`'s `getPipeFrequency`, the actual acoustics-derived value from
`tools/pipe_scale`, not a generic equal-tempered formula) when that MIDI
note has a matching pipe in the loaded scale, and highlights that pipe's
mesh while it sounds (`app.js`'s `highlightPipe`). Not every catalog tune's
notes fit every note set (see `docs/research/08-note-selection-
optimization.md`'s coverage numbers) — when a note has no matching pipe,
playback falls back to an equal-tempered frequency for that one note and
says so plainly in the live status line, rather than silently skipping or
mis-highlighting. A running status line and an end-of-tune summary state
how many notes actually matched a real pipe. This is still the same
monophonic-sine-tone honesty caveat as the single-note preview above — a
timing/pitch/visual preview, not a simulation of the finished organ's
real voice.

Entries without a `tune_file` (no transcription yet) show their real
metadata (composer, year, source, PD basis) with an honest "not yet
transcribed" label instead of a disabled-looking play button — per this
project's standing rule of never silently implying something exists that
doesn't.

## Regenerating the book PDF for this page

`book/build/` is git-ignored (generated output). The link on this page
points at a committed copy under `viewer/downloads/barrelwright-manual.pdf`
— regenerate and re-copy it whenever chapters change:

```sh
python3 book/build.py
cp book/build/barrelwright-book.pdf viewer/downloads/barrelwright-manual.pdf
```

This isn't automated by CI yet (no workflow exists in this repo for it) —
a real gap, tracked in `docs/progress.md`, not hidden.
