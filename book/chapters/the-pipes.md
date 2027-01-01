# The Pipes

This chapter covers the part of the instrument with the least room for
error: the flue pipes themselves, and the real acoustics formulas this
project's `tools/pipe_scale` generator uses to turn a note number into a
cuttable part. Everything here is implemented, tested code
(`tools/pipe_scale/scale.py`, `svg_export.py`, `cli.py`), not aspiration —
8 of the physics module's original unit tests, grown to 23 across the
project's work on this subsystem, pass against the pitch formula directly
and against hand-checked generated output.

## Two pipe shapes, one formula family

A flue pipe resonates as an air column driven by the edge tone described
in *How a Barrel Organ Speaks*. There are two constructions:

- **Open pipe** (open at both the mouth end and the top) resonates at its
  fundamental when the sounding length is close to **half a wavelength**.
- **Stopped pipe** (capped at the top) resonates at a **quarter
  wavelength** — one octave lower than an open pipe of the same physical
  length, which is why small organs build their bass notes stopped to
  keep the case compact.

Real pipes speak slightly flat of the ideal column length, because the
moving air effectively "sees" a bit of extra length at each open end (the
*end correction*). `scale.py` implements the standard approximations
directly:

```
open pipe:    L_sound = c / (2f) - 0.6 * D
stopped pipe: L_sound = c / (4f) - 0.3 * D
```

where `c` is the speed of sound (343,000 mm/s at roughly 20°C), `f` is the
target frequency in Hz (standard equal temperament,
`f = 440 * 2^((midi-69)/12)`), and `D` is the pipe's internal width at the
mouth. This is not invented for this project — it's the standard
end-corrected open/stopped pipe-resonance relation found across public
academic and educational acoustics sources.

## How fat each pipe is

Mouth width shrinks by a fixed geometric ratio each octave (a "halving
number"). For square wooden pipes specifically — both practical
organ-building sources and a 2023 peer-reviewed acoustics paper (Rucz et
al., *Forum Acusticum*) agree — **mouth width equals the pipe's own
internal width**, not some fraction of it; the mouth is simply as wide as
the box. `scale.py`'s rule:

```
width(note) = base_width * 2 ^ (-(note - lowest_note) / halving_interval)
```

`base_width` and `halving_interval` are configuration values, not
hard-coded constants — a builder can choose a fatter, louder bass or an
all-thin, compact instrument. The default halving interval (10 semitones)
is deliberately steeper than the 12–13 semitone "normal scale" used in
full-size church organs, because a hobby organ's case is short on depth;
width is clamped to a configurable range (default 10–70mm) since a mouth
narrower than about 10mm gets too fussy to voice by hand, and a panel
wider than about 70mm starts to strain a hobby laser bed or a sheet of
plywood. Depth equals width — pipes are square in cross-section, the
single biggest simplification versus a traditional tapered pipe, and the
entire reason these pipes can be built from flat sheet stock with no
tapering machinery at all.

## The mouth cut-up

Cut-up — the mouth's height, lower lip to upper lip — is set at **1/4 of
the mouth width** by default, the low end of the 1/4–1/3 range organ-
building references give for normal voicing. A lower cut-up speaks more
readily at low pressure but is quieter and slower to start, which is
exactly the trade-off this project wants for a hand-cranked instrument
with a modest bellows. This default is independently corroborated by a
genuinely public-domain primary source: George Ashdown Audsley's *The Art
of Organ-Building* (1905) states the same 1/4 ratio directly and calls it
the standard.[^audsley1905] A separate, lower-pressure-specific passage in
John W. Hinton's 1881 *Practical Organ-Building* recommends a *taller*
cut-up (around 1/3) for a deliberately very-low-pressure chamber organ —
the opposite direction from this project's own "lower pressure, lower
cut-up" assumption. This is recorded as an honest open disagreement
between two period authorities, not silently resolved one way, because
neither historical number transfers cleanly to this project's own, even
lower pressure target.

![A pipe's windway and registered languid rabbet](../images/fig-windway-registration.png)

## Putting it together: total cut length

```
total_length = sounding_length
              + cut_up
              + foot_allowance          (default 25mm)
              + (stopped ? cap_overlap : 0)
              + voicing_margin          (default +8%, trimmed at tuning time)
```

The **voicing margin** matters more than it looks. Theoretical sounding
length always speaks slightly flat in practice — glue-joint thickness,
voicing quirks, the exact air density on build day — so pipe builders cut
a flue pipe a little long and trim it to pitch at assembly, never to the
bare calculated number. `scale.py` bakes in a conservative default margin
for exactly that reason, and the tuning jig (see *Tuning and
Verification*) is specifically a cut-to-pitch fixture, not a "does it make
a sound" check.

## Making the voicing-sensitive parts hard to get wrong

Only two dimensions in the whole pipe are genuinely critical to voice by
ear or by gauge: the windway air-slit gap and the mouth cut-up height —
this is not this project's own guess, it's the original designer of the
reference plan set saying so directly in a 2001 public forum post. Every
other dimension has real tolerance. The generator's response is to remove
the chance of a *silent* assembly mistake around those two numbers, not
just to compute them more precisely:

1. **A registered rabbet, not a free edge, for the languid.** Instead of
   gluing a flat languid against the foot block and hoping its edge sits
   parallel to the lower lip at the right depth, the foot block gets a
   stepped shelf sized exactly to the languid's own thickness. The
   languid can only seat flush at one depth and one angle, because the
   step itself defines both — turning "align it by eye" into "does it sit
   flush," which is easy to verify visually.
2. **A dedicated, exact-thickness windway-gap shim as its own generated
   part**, sized directly from `scale.py`'s computed windway gap for that
   note, rather than a scrap of cardboard eyeballed to "about right."
3. **A friction-fit hose collar sized to the pipe's own computed minimum
   feed bore** (from `pipes.json`), instead of a hand-drilled hole of
   whatever size happened to be on hand — a mismatched bore is a
   documented, real-world cause of a starved or turbulent pipe.
4. **3D printing can remove the assembly step entirely**: a printed foot
   with the windway gap already correct in the print, no separate languid
   insertion at all. This is the strongest argument for a 3D-printed foot
   specifically — not because printing is more precise in the abstract,
   but because it eliminates the one assembly step most likely to cause a
   silent, hard-to-diagnose failure.

## Engraving and joints

Every generated pipe panel carries four engraved layers, toggleable per
build: a Helmholtz dot-notation note name on the foot (the historical,
public-domain pitch-notation convention, not an invented scheme), an
optional purely decorative flourish on the front (off by default), a full
identification label on the back (note, MIDI number, frequency, open or
stopped — never visible once installed, so it can be as verbose as
useful), and matching index letters on every pair of edges that join
together. Joint style is selectable per build: a plain straight butt cut
works at any tier and on any tool; a finger (box) joint is self-aligning
and stronger but only really practical at the laser-cut makerspace tier —
see *Materials and Tiers*.

## The cardboard tier builds a different shape, on purpose

A rigid-panel pipe — four separate side panels, a separate foot block, a
separate cap — makes sense at the hardware and makerspace tiers, where
finger joints and rabbets are genuinely easy to cut precisely. For the
trash tier, this project's generator instead produces a **single folded
net**: front, right, back, and left faces laid out in a row with fold
lines between them, one glued or taped seam closing the loop, and a base
flap folding in to close the bottom — the way a real cardboard duct or box
is actually built, with one seam to seal instead of every panel edge. The
foot label and the feed-bore/languid-rabbet features move onto the back
face's flap in this layout; a mandatory "SEAL THE INSIDE" note is always
printed on the net itself, since cardboard is porous regardless of how few
seams it has.

## What's genuinely unverified here

- **The lip-material cut-up adjustment** used by the project's in-browser
  generator (a small +7%/+15% bump for cork-faced or folded-cardboard
  lips versus a hardwood baseline) is a clearly labeled engineering
  assumption, not a measured or sourced constant — a physically sensible
  direction, not false precision.
- **A derivable languid-thickness rule**, sourced from Audsley's 1905
  text (languid front-edge thickness ≈ 1/4 of the mouth's own cut-up
  height), has been identified but not yet implemented — the generator
  still applies one flat default thickness to every pipe in the rank
  regardless of size.
- **Nicking** — a row of small sawtooth notches along the languid or
  block edge that smooths the wind sheet as it leaves the windway — is a
  real, historically documented voicing technique (period sources list it
  as one of six factors that govern a pipe's tone) that this project's
  generator does not implement or model at all yet.
- **No physical pipe has been built and voice-tested against any of these
  numbers.** Every dimension above is verified against the formula it's
  derived from and against hand-inspected generated output, not against
  a real pipe actually speaking at the target pitch. The tuning jig in
  *Tuning and Verification* is exactly the step that would close that
  gap, and hasn't been run yet.

[^audsley1905]: George Ashdown Audsley, *The Art of Organ-Building*
(1905) — see Appendix: Further Reading.
