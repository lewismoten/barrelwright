# The Case and Base

The case is the structure that holds every other stage together, and —
per this project's own founding complaint about the reference plan set —
it's also where a fixed-size assumption can quietly break everything
built before it. This chapter covers `tools/case_layout`, the generator
that computes the case from the actual pipe dimensions a configuration
produces, never from a guessed size.

## Why this generator reads real pipe data instead of assuming a size

One of the most repeated complaints in public commentary about the
reference plan set this project replaces was that bass pipes had to be
mitered to fit the case, with no angles or lengths given, forcing
repeated rebuilds — a case built to a fixed assumed width that didn't
actually match the pipes it needed to hold. This project's case generator
instead consumes the real `pipes.json` file produced by the pipe
generator — every pipe's actual computed width, depth, total length, and
whether it's stopped or open — so a config change that grows a pipe (more
notes, a wider scale) is reflected in the case automatically, rather than
discovered as a pipe that doesn't fit a case already built to old
numbers.

## The pipe bay: stepped, not flattened

A stopped pipe runs roughly half the sounding length of an open pipe at
the same pitch, which means the boundary between stopped (bass) and open
(treble) pipes in a rank is a real, visible jump in required case height
— not a smooth curve. Rather than forcing the entire pipe bay up to the
tallest open pipe's height everywhere, the generator groups pipes into
contiguous stopped/open runs and gives **each run its own height
allowance** — a stepped bay. For the project's own 20-note example
configurations, this step measures 100–140mm at the stopped/open
boundary, confirmed non-zero and tier-appropriate rather than flattened
away by the layout math.

Within a region: width is the sum of each pipe's own width plus a 6mm
clearance gap between every adjacent pair, so pipes never touch and there
is room to lift one straight out one-handed (the pipe rack's own test, see
*Builder Success Factors*); depth is the tallest pipe's own depth plus a
12mm wall clearance for hose routing and lift-out room at the back; and
height is the tallest pipe's effective height plus 15mm of headroom for
hose dressing above the pipe top.

![Exploded view of the case: base, sides, front, back, pressure-box lid](../images/fig-case-exploded.svg)

## A forward-looking hook for bent pipes

`tools/pipe_scale` doesn't generate bent-pipe data yet (see *The Pipes*
and *Appendix: Further Reading* for the acoustic-shortening correction
that bend support will eventually need), but the whole point of a bend is
fitting a long bass pipe into a shorter case — so the case layout's
effective-height calculation already honors two forward-looking fields on
a pipe record, a bend angle and a bend position, projecting the run past
the bend by the cosine of that angle off true vertical. A 90° bend
contributes roughly zero extra case height for the run past it; a 45°
bend contributes about 71% of its own remaining length. This is a simple
geometric footprint projection, separate from and in addition to the
acoustic-shortening correction that changes a bent pipe's *sounding*
length — the two apply independently once bend support actually lands in
the pipe generator.

## Panel layout

A simple rectangular box: base, two side panels, front, back, plus a
separate pressure-box lid sized to the pressure-box bay's own footprint
(not the whole case), since the pipe bay is serviced through the pipe
rack, not through the lid. The pipe bay and the pressure box sit side by
side; overall case width is their combined width plus clearance, and
overall case depth and height are the larger of the two bays' own depth
and height plus panel thickness on both sides.

**The pressure-box bay is currently a placeholder** — a reasonable
default footprint (150×120×80mm for a 20-note configuration), because the
pressure-box generator itself doesn't yet exist as a standalone tool.
This is stated in the generator's own output, not hidden: replace it with
real computed numbers once that generator is built.

## Panel thickness and joints, by tier

| Tier | Joint method | Typical stock |
|---|---|---|
| Trash/thrift | Glued straight (butt) corners, laminated ribs for stiffness | 4mm heavy cardboard/foamboard |
| Hardware-store | Butt-jointed and screwed | 12mm (1/2in) plywood |
| Makerspace | Laser-cut finger joints | 6mm plywood |

Joint and engrave geometry is reused directly from the pipe generator's
own finger-joint math and index-letter convention, not reimplemented —
the same "consistent builder experience" principle applies to every
generator in this project.

## When a panel needs a center brace

A thin, wide case panel — especially the base, spanning the full case
width — can sag under its own weight plus the pipe rack's point loads.
There is no organ-case-specific structural span table in the public,
unrestricted sources this project draws from, so this generator adapts a
general plywood shelf-span practice instead, stated honestly as an
adaptation and not a case-specific engineering calculation: published
plywood shelf-span data shows a 3/4in panel under a light load spanning
roughly 940mm before sag exceeds a common cabinetry limit, a ratio near
49:1, tightening toward 36–40:1 under a heavier load. The generator uses
**40:1** as a single conservative threshold, reasoning from the
heavier-load end of that range because case panels carry point loads
(the pipe rack, hose routing, crank hardware) rather than a uniform light
shelf load. Every one of the project's own example configurations' case-
width-spanning panels — base, front, back — currently trips this
threshold at every material tier for a roughly 850–1000mm-wide 20–26-note
case. That is expected, not a flaw to quietly work around: the generated
SVG draws a dashed centerline with the reason text directly on the panel,
and the documented fix is a glued-in center divider or rib at that line,
which doubles as a useful pipe-rack mounting rail. A real prototype build
— not yet done — is the actual verification this adapted threshold still
needs.

## Strap-carry and small-cart options, off the same case

Real busker and barrel-organ precedent confirms both carry styles are
established, not novel: Dean Organ Builders describes a hand-turned
roll-playing busker organ carried on a shoulder strap specifically
because it needs to be genuinely portable for street work, and a COAA
journal article documents a commercial 20-note "bauchorgel" (belly organ)
weighing only 12 pounds with a leather neck strap, alongside a
builder-documented cart frame using screwed, not glued, fasteners
specifically in case disassembly is ever needed. This project's design
choice follows that same researched precedent: both a chest-strap mount
and a small-cart mount are supported off the **same case**, sharing every
other panel — only this one stage differs between a worn build and a
cart-mounted build. The mounting-point geometry itself (stage 14 proper)
is not yet built; this chapter records the researched precedent and
design choice the eventual generator will implement.

## An optional motor mount, deliberately additive

A small, generic mounting plate generates only when requested, with its
filename suffixed `_OPTIONAL` so it's unmistakable in a parts pile.
Requesting it never changes the case's own required dimensions — it
bolts on beside the crankshaft, not load-bearing for anything else,
matching this project's standing rule that the base kit is barrel- and
crank-driven and works correctly with neither a motor nor MIDI hardware
installed.

## Dry-fit before you commit to glue

Per this project's own staged-isolation testing principle: dry-fit every
other completed stage into the case, with clamps only, before any
permanent fastening. Two concrete checks support that by-hand procedure:

1. **Square check** — measure both corner-to-corner diagonals of the
   assembled base or front frame; equal within a small tolerance means
   square, the standard carpentry test, not anything invented for this
   project.
2. **Pipe-bay fit check** — walk every real pipe from the actual
   `pipes.json` and confirm it's assigned to a bay region and fits that
   region's depth and height with the same clearances the layout was
   built from, reporting specific failures (which pipe, which dimension,
   by how much) rather than a bare pass or fail. This catches exactly the
   failure this chapter opened with: a config edit that grows a pipe after
   the case was already built to the old numbers.

## What's deferred, not forgotten

- **Real pressure-box dimensions**, once that generator exists, replacing
  the current 150×120×80mm placeholder.
- **The strap/cart-mount generator itself** — the precedent and design
  choice are recorded above; the actual mounting-point geometry code is
  not yet written.
- **Crank-side clearance**, which depends on the crankshaft geometry this
  project's drivetrain work computes — not yet integrated into the case
  width and depth calculation.
- **Viewer wiring** — the three-dimensional viewer does not yet render
  these case panels; it already carries a "case/panels" placeholder row
  waiting for this.
