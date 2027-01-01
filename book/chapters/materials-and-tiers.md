# Materials and Tiers

Every part in this kit has at least two build paths, and most have three.
Pick per *part*, not per instrument — the project's configuration file
lets every single part name its own tier, so a builder can start entirely
free and upgrade one part at a time later without redesigning anything
else. The goal isn't "a cardboard organ" as a gimmick; it's that the
*same* configuration and the *same* generated cut files work whether
you're cutting to a printed template with scissors at your kitchen table
or sending an SVG to a library makerspace's laser cutter.

## The three tiers

- **Trash/thrift tier** — built from things you likely already have, or
  can get free or nearly free: cereal boxes, shipping boxes, worn-out
  cloth, thrift-store leather goods, fish-tank tubing, wine corks, CDs,
  kitchen utensils. This is a first-class tier, not a weaker substitute —
  several of this instrument family's most experienced builders recommend
  *starting* here even when better tools are available, specifically
  because it's the cheapest place to make and recover from a mistake
  while you're still learning to voice a pipe by ear.
- **Hardware-store tier** — basic plywood, dowels, wood screws, hardware-
  store bolts and wing nuts, vinyl tubing — the middle tier most builders
  land on for a keeper instrument without machine-shop access.
- **Makerspace tier** — laser-cut plywood or acrylic, 3D-printed parts,
  vinyl-cut rolls — available to far more people than a home shop today,
  through public library and community makerspaces, even without owning
  any of that equipment personally.

## A real reuse-first list

These are framed deliberately as "things you likely already have," not as
consolation-prize substitutes:

| Material | Source | Used for |
|---|---|---|
| Cereal/cracker box board | Recycling bin | Pipe body panels (treble), windway shim, tracker-bar template |
| Corrugated shipping boxes | Any delivery | Larger (bass) pipe panels, case panels, structural ribs (laminated 2–3 layers) |
| Worn cotton shirts/pillowcases | Closet, thrift store | The cloth hinge layer of bellows and reservoir gussets |
| Old leather belts/jackets/shoes | Thrift store | Real leather gussets and valve facings, pieced from strips |
| Duct/packing tape | Hardware or dollar store | The airtight layer over a cloth bellows hinge |
| Fish-tank airline tubing | Pet store | Wind feed hose, sized per pipe |
| Wine/bottle corks | Recycling, thrift store | Stopper caps for small stopped pipes |
| Wooden spoons, chopsticks, paint-stir sticks | Kitchen drawer | Crank handle, connecting rods, pulley axles |
| CDs/DVDs, old record LPs, lids | Recycling | Drive discs and pulleys |
| Waxed milk/juice cartons | Recycling | Small valve flaps — the wax lining is naturally closer to airtight |
| Rubber bands, bicycle inner tubes | Junk drawer, bike shop | Relief-valve spring tension, hinge return tension |
| A picture-frame glass or food-lid offcut | Thrift store, kitchen recycling | The pressure-box inspection window |

That last row is a reminder that the failure point in a thrifted window
is almost never the window material itself — it's the seal around it
(see *Builder Success Factors*).

## Picking a tier doesn't change the dimensions

Every panel, bore, and angle comes from the same generator regardless of
which tier you choose for that part — the configuration drives a laser-
kerf-compensated finger-jointed SVG at the makerspace tier and a plain
printable cut template at the trash or hardware tier, from the exact same
underlying numbers. Changing tiers changes *how a part is cut*, never
*what size it is*.

## The one real trade-off per part

Picking a tier is never free; each one trades something real for
something else:

- **Cardboard pipe bodies** are genuinely buildable with scissors and
  tape, and this project's cardboard-tier generator now produces a single
  unfolded net (four faces in a row, folded into a box with one glued
  seam — not four separate panels needing sealed joints on every edge),
  closer to how a real cardboard duct is actually made. The trade-off:
  cardboard is porous regardless of seam count, so every cardboard part
  that carries air needs an internal seal coat, and it wears faster at a
  pipe's lip, which is why even the cheapest tier gets a harder
  reinforcing strip at that one edge.
- **Finger (box) joints** at the makerspace tier are stronger and
  self-aligning — a finger only fits its matching slot one way — but
  they're realistically *harder*, not easier, to cut by hand from
  cardboard with scissors, so the trash and hardware tiers default to a
  plain straight butt joint instead, with index letters marking which
  edge goes where.

![Straight butt joint vs. finger joint](../images/fig-finger-joint.png)

![A cardboard pipe body as one folded net](../images/fig-cardboard-net.png)

- **Bellows gusset material** is the one part where the trade-off is
  least forgiving. Traditional leather is the best-documented and most
  repairable choice but is its own skill and sourcing problem for a
  first-time builder; rubberized cloth or the project's own cloth-plus-
  duct-tape default is cheaper and more accessible, explicitly endorsed
  by the traditional restoration community itself when leather isn't
  practical, but fails first at the fold corners if construction is
  sloppy. Fully synthetic cloth with no rubberized or leather reinforcement
  is the one option experienced builders repeatedly warn against for
  anything load-bearing. See *The Wind System* and *Builder Success
  Factors* for exactly where to spend a little more if you can.
- **A 3D-printed pipe foot** can fold the windway-registration step and
  the languid insertion into a single printed part with no assembly error
  possible at all — genuinely removing a failure mode, not just cutting a
  part more precisely. A laser-cut foot still needs that languid seated
  by hand into a registered rabbet (see *The Pipes*).
- **Reservoir weight or spring**: a thrift-store belt buckle or heavy
  washers (weighted) versus a bicycle inner-tube strip or salvaged pen
  spring (sprung) at the trash tier, versus a 3D-printed calibrated weight
  shell or a laser-cut spring-steel shim at the makerspace tier — the
  spring-steel shim is flagged honestly as the one sub-part genuinely
  hard to DIY at any tier; a specialty order is often the practical answer
  even for an otherwise all-makerspace build.

## Decoration is a separate toolkit, on purpose

Everything in this chapter and the rest of the book is about *function* —
what a part does and what it's made of. Purely decorative finishing
(title pages, chapter-opener capitals, case ornament, through-cut grille
patterns, pipe labels) lives in a separate, already-built toolkit:
`book/print-room/`, the "Organ Print Room," contributed as real, editable
SVG under an open license. Open `book/print-room/Organ-Print-Room.html`
locally to use it — no install, no network connection required. It
explicitly does **not** cover labeled mechanical or technical diagrams
(a pipe's cross-section, a bellows cutaway); those stay in this book's own
figure list (`book/images/NEEDED-IMAGES.md`). If you want a grille pattern
on a pipe-bay face, a case ornament, or printed pipe labels, that toolkit
is where to look — see its own `README.md` for the case/pipe mark
families, the through-cut opening patterns, and the honest caveat that
none of its openings have been acoustically tested, only checked for
having no floating/disconnected cut pieces.

## How to actually choose

A reasonable first build: trash tier for the pipe bodies and bellows
gusset (cheapest place to make your first voicing mistakes), hardware
tier for the case and drivetrain (a keeper instrument's structure
shouldn't flex), and makerspace tier only where precision genuinely
matters and you have access — the finger-jointed pressure box, or a
3D-printed pipe foot if you want to skip the languid-registration step
entirely. Upgrade part by part from there; nothing about this project's
design forces an all-or-nothing material choice.
