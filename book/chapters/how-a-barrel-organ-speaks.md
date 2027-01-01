# How a Barrel Organ Speaks

Before the how-to chapters, it helps to have a plain-language picture of
the whole mechanism: how moving air through a shaped wooden box makes a
musical pitch, how a barrel or roll decides *which* pitches sound *when*,
and how one hand turning one crank makes all of it happen at once. Nothing
in this chapter is new engineering — it's the mental model the rest of the
book builds on, stated without the formulas (those come later, in
*The Pipes*, *The Wind System*, and *The Drivetrain*).

## Air plus a shaped box equals a pitch

Every pipe in this instrument is a **flue pipe** — the same basic
mechanism as a tin whistle or the pipes in a church organ, just built
from flat panels instead of a round tube. Air under modest, steady
pressure is forced up through the pipe's **foot** into a narrow slot
called the **windway**. That thin sheet of air shoots across a gap and
strikes a sharp edge — the **upper lip** of the **mouth** — and that
collision is inherently unstable: the air sheet flips back and forth
across the edge many times a second, shedding little puffs of turbulence
into the pipe's body above. This flickering is called an **edge tone**,
and on its own it's just noise, not music.

What turns that noise into a pitch is the column of air inside the pipe's
body above the mouth. That column has a natural resonant frequency, the
same way blowing across the top of a bottle makes a note determined by
how much air is inside it. The edge tone's flickering, which starts out
random, gets pulled into lock-step with whatever frequency the air column
above it wants to resonate at — and once it locks in, the pipe speaks a
clean, sustained pitch instead of a hiss. This is why a flue pipe needs a
moment to "settle" when air first reaches it (a light chiff or breathiness
at the very start of the note, which good voicing minimizes but can't
fully eliminate), and why the column's own length is what determines
pitch, not how hard you blow.

A **stopped pipe** (capped at the top) sounds a full octave lower than an
**open pipe** (open at both ends) of the exact same physical length,
because a capped air column only fits a quarter of a sound wave inside it
where an open column fits half. That single fact is why small organs
build their lowest, longest-sounding notes as stopped pipes — it lets a
bass pipe speak a proper low pitch without needing double the case depth
an open pipe of that pitch would require. See *The Pipes* for exactly
where this project draws the line between stopped and open construction,
and the real formulas behind pipe length, width, and mouth proportions.

![Anatomy of a flue pipe, foot to cap](../images/fig-pipe-anatomy.png)

## Steady air, not just air

A flue pipe's pitch and tone both depend on a *steady* pressure arriving
at the foot — wobbly air pressure makes a wobbly pitch, the same way an
unsteady breath makes a wavering note on a recorder. A hand crank cannot
deliver steady pressure directly; a human arm pumps in surges. The wind
system's job (detailed in *The Wind System*) is to absorb those surges
before they ever reach a pipe: a crank-driven bellows pumps air in pulses
into a **reservoir**, whose weighted or sprung lid smooths those pulses
into continuous, even pressure, the same two-stage pattern every source
on pipe-organ wind systems — hobby-scale and cathedral-scale alike —
converges on independently.

![A bellows feeding a weighted reservoir](../images/fig-bellows-reservoir.png)

## A program, mechanically read

A barrel organ's whole point is that it plays a piece of music without a
keyboard player — the "program" (which notes sound, and when) is stored
physically rather than performed live. In the simplest, base-kit version
of this instrument, that program is a **pinned barrel**: a cylinder
studded with pins and staples at specific positions, turned slowly by the
crank. As each pin rotates past a fixed row of levers, it lifts one lever
just long enough to open that note's air valve, then releases it. Turn
the barrel steadily and the pattern of pins becomes a tune.

The same idea works with a **paper or plastic roll** instead of a barrel —
a long strip with a row of holes punched at the positions where notes
should sound, read by a fixed row of pins called a **tracker bar** as the
roll winds past. A roll is easier to produce and store than a pinned
barrel (punch a new one instead of re-pinning a cylinder), which is why
this project's optional program-reader stage supports rolls and
accordion-folded booklets alongside the base kit's barrel, and why a
microcontroller-driven MIDI reader — the modern version of the same
idea, reading a digital file instead of physical holes — can swap in
without touching anything else in the instrument. See *The Music* for how
all three actually work, and how a builder chooses between them.

![A music roll's hole pattern passing a tracker bar](../images/fig-roll-and-spool.png)

## One crank, three jobs at once

Turning the crank on a working barrel organ does three mechanically
linked things simultaneously, and it helps to see them as three separate
jobs sharing one input shaft rather than one vague "it just plays":

1. **It pumps the bellows.** Cams or an offset on the crankshaft push and
   pull the feeder bellows through their stroke, which is the organ's only
   source of moving air.
2. **It smooths itself out.** A flywheel on the same crankshaft stores
   rotational energy during a strong stroke and gives some back during a
   weak one, damping out the unevenness of a human arm before it reaches
   the barrel or the bellows. A gear or pulley reduction (commonly a worm
   gear in real hand-cranked organs) then turns the barrel or roll much
   more slowly and steadily than the crank itself turns — see
   *The Drivetrain* for exactly how much mass and what gear ratio that
   takes, and why the honest numbers come out heavier than you might
   expect.
3. **It advances the program.** The same reduced, steadied rotation turns
   the barrel or winds the roll forward at a musically useful, constant
   rate — one pin or hole spacing per unit of musical time — so the tune
   plays at a consistent tempo regardless of exactly how evenly the crank
   was turned.

All three jobs trace back to one shaft and one hand, which is the entire
mechanical elegance of the instrument: no motor, no batteries, no
separate winding step — just sustained, reasonably steady turning.

## Reading the rest of this book with that picture in mind

Every later chapter is a deeper, more exact version of one piece of this
same story: *Materials and Tiers* covers what you can actually build these
parts from; *The Pipes*, *The Wind System*, and *The Drivetrain* give the
real formulas behind the pitch, the air supply, and the crank mechanism
respectively; *The Case and Base* and *The Music* cover the structure that
holds everything and the program that drives it; and *Tuning and
Verification* covers how to confirm, at each stage, that what you built
actually does what this chapter just described.
