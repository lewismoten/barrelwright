# Research: self-playing organs and related bellows/percussion mechanisms

## What "self-playing" patterns we're borrowing

Every automatic-music mechanism in this family (pinned barrel organs, punched-
book fairground organs, paper-roll orchestrions, music-box combs, player
pianos) shares one structure: **a durable, re-readable program drives a simple
binary reader, which drives air valves or strikers**. The differences are only
in the program medium and the reader:

| Medium | Reader | Precedent |
|---|---|---|
| Pinned wooden barrel | pins lift keys/levers as the barrel turns | classic barrel organ, cylinder music box |
| Punched cardboard book (fan-folded) | pins/wire fingers through holes open valves | large fairground/dance organs |
| Paper roll | a tracker bar (row of holes) reads the roll directly as the valve | player piano; some small hobby organs in this family use the roll itself as the valve, skipping a separate pneumatic pallet — a general, long-public-domain mechanical idea, per `01-history-and-precedents.md` |
| MIDI file | a microcontroller reads timed note-on/off events and fires solenoid valves | modern retrofits of all of the above |

Our build stages map directly onto this table: the **base kit uses a pinned
barrel** (simplest mechanical reader, zero electronics, matches "cheap and
easy" and the classic name "barrel organ"); the **optional MIDI playback
stage** swaps the barrel reader for a microcontroller + solenoid valve manifold
without touching the wind system, pipes, or case — because all four program
media above ultimately just need to open and close the same air path to the
same pipes. This is the single biggest design decision for the "additional
things besides pipes" part of the brief: build the air path and valve
interface once, and let the *program source* (barrel pins, punched card, or
MIDI) be a swappable module.

## Conductor figures, percussion, and "don't build this yet"

Fairground/busker organs with a moving conductor figure, xylophone, triangle,
bass drum, etc. all drive those extras off the **same barrel/roll program**,
just with extra pin tracks or tracker-bar channels dedicated to a striker
solenoid or cam instead of a pipe valve. Mechanically this is additive, not a
redesign — which is exactly why the brief is right to flag it as something
that "starts to get complex" and worth deferring. We're treating percussion
and the conductor figure as a **documented future stage** (same program
interface, additional striker hardware) rather than building them into the
base kit, so the fool-proof core doesn't inherit their part count and timing-
alignment fuss. Tracked in `docs/design/02-build-stages.md` under "future
stages," not in the default config.

## The Hydraulis: an ancient precedent for our test-pressure rig

Hero of Alexandria's *Pneumatics* describes the Hydraulis, an ancient water
organ: a hand pump forces air under an inverted vessel standing in water,
and the displaced water's weight presses steadily on the trapped air,
smoothing the pump's pulses into steady wind for the pipes — the exact
wind-smoothing role our reservoir plays, just using water pressure instead
of a weighted lid. This genuinely ancient, well-documented technique is the
real-world basis for the bucket-gasometer constant-pressure test rig in
`jigs/test-pressure-rig.md`, not a novel trick invented for this project.

## Cuckoo clocks: proof bellows scale down cleanly

A cuckoo clock's bellows are a useful small-scale validation case because
they are a *complete*, mass-produced, century-proven instance of exactly our
wind system at a much smaller size: two small wedge bellows, pumped by cams on
the clock movement (a mechanical "crank," just driven by a falling weight
instead of a hand crank), each feeding one small flue whistle, tuned a minor
third apart, at very low pressure and flow. The fact that this has worked
reliably and cheaply for ~200 years at toy scale is the strongest evidence
available that our compact, low-pressure design target
(`03-wind-system-bellows-reservoir.md`) is not optimistic — if anything, a
busker organ's bellows and reservoir are *larger* than a cuckoo clock's per
pipe, giving real margin.

## Church organs: the stop-pull idea, properly scoped

The brief's "a stopper that you pull to change the sound overall" is a direct
reference to a church/chamber organ's **stop action**: a slider or valve under
a rank of pipes that the player opens or closes, changing which ranks sound
without changing the wind supply or the barrel/roll program. Implementing one
rank-selecting slider in the pressure box — i.e. the air path from the
reservoir to one *group* of pipes can be shut with a single pull — is a small,
well-scoped addition once the pressure box exists, and is recorded as the
first future-stage candidate after the base kit works, per the brief's own
"nice feature, but later."

## Why this doesn't change the base-kit design

Everything above is additive at the air-path or program level: a conductor
figure needs a striker and a program channel; percussion needs a striker and a
program channel; MIDI needs a program-reader swap; a stop-pull needs one
slider. None of them require changing pipe scaling, bellows/reservoir sizing,
or the pressure box's core plumbing. That's the design property we're
protecting by keeping those out of the fool-proof base kit's required stages.
