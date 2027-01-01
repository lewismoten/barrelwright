# Needed illustrations for The Barrelwright Manual

**Update 2027-01-01:** the `book/print-room/` toolkit (Lewis's
"Organ-Print-Room", MIT/OFL-licensed, credited to Smithsonian object pages,
a John Moran auction listing, and Melvyn Wright's roll-editor manual — see
`book/print-room/README.md`) already supplies real, editable vector
**decoration**: title pages, chapter openers with framed illuminated
capitals, borders/corners/rosettes/flourishes, case and pipe ornament
families, through-cut grille patterns, and a pipe-label generator. Two
rows below (`fig-title-plate`, `fig-chapter-opener`) are now marked
**covered** by that toolkit instead of needing an AI-generated raster
image — see `NEEDED-IMAGES.csv`'s `status`/`toolkit_asset` columns.

**Update (later same day):** all 8 remaining technical diagrams below have
also been delivered — as `book/images/fig-*.svg` — and are marked
**delivered** in `NEEDED-IMAGES.csv`. Provenance note: these were
**generated directly as SVG markup** (procedurally authored vector paths,
matching the same general approach as the print-room toolkit), not
produced by an AI raster image generator and then traced to vector. The
prompts below describe the look that was targeted, not the production
method actually used — keep that distinction in mind if you reuse this
list for a future figure.

What the toolkit does **not** provide — its own README says so directly —
are labeled mechanical/technical diagrams (a pipe's cross-section, a
bellows cutaway, an exploded case view). The 8 figures below were the
genuinely-needed technical diagrams the toolkit doesn't cover, styled to
match the engraved line-drawing plates common in organ-building literature
of the 1870s–1910s (Audsley's *The Art of Organ-Building*, 1905, is the
visual reference point — black-and-white, fine cross-hatched shading,
labeled leader lines, no color, no modern rendering). Each entry below
matches a row in `NEEDED-IMAGES.csv` — same id, same prompt text, just
readable without a spreadsheet.

If you need a new figure beyond this list, either approach works: paste
the prompt text into an image generator and save a raster result as
`book/images/<id>.png`, or author SVG markup directly (procedurally or by
hand) and save it as `book/images/<id>.svg` — the book build handles
either extension the same way (`book/build.py` rasterizes `.svg` via
`rsvg-convert` for the PDF pass; both render fine in a browser read of the
plain Markdown).

---

## fig-pipe-anatomy — *the-pipes* chapter
**Caption:** Anatomy of a flue pipe: foot, languid, windway, lower lip,
mouth, upper lip, body, cap/stopper
**Aspect ratio:** 4:5

> A detailed black-and-white engraved technical diagram in the style of an
> 1890s organ-building treatise plate, showing a single labeled
> cross-section of an organ flue pipe. Label every part with thin leader
> lines and small serif capital letters: FOOT, LANGUID, WINDWAY, LOWER
> LIP, MOUTH, UPPER LIP, BODY, CAP (STOPPER). Fine cross-hatching for
> shading, no color, no gradients, high contrast on cream/aged-paper
> background, steel-engraving line quality, antique technical illustration
> style, no modern elements, no photorealism.

## fig-windway-registration — *the-pipes* chapter
**Caption:** The languid seated in its registered rabbet, with the
windway-gap shim in place
**Aspect ratio:** 4:3

> A black-and-white engraved exploded-view technical diagram, 1890s
> organ-building treatise style, showing a pipe foot block with a stepped
> rabbet/shelf, a flat languid piece seated into it, and a thin shim
> indicating the windway gap. Cross-hatched shading, labeled with fine
> leader lines (RABBET, LANGUID, WINDWAY GAP, FOOT BLOCK), antique
> engraving line quality, cream aged-paper background, no color.

## fig-finger-joint — *materials-and-tiers* chapter
**Caption:** Straight butt joint versus finger (box) joint panel edges,
side by side
**Aspect ratio:** 16:9

> Two black-and-white engraved technical diagrams side by side in the
> style of an 1890s craftsman's manual, left panel showing a plain
> straight butt-jointed box corner, right panel showing an interlocking
> finger-joint (box-joint) corner with alternating rectangular tabs. Fine
> cross-hatched shading, labeled STRAIGHT CUT and FINGER JOINT beneath
> each, antique engraving style, cream background, no color.

## fig-cardboard-net — *materials-and-tiers* chapter
**Caption:** A cardboard pipe body as a single unfolded net with fold
lines and one glue seam
**Aspect ratio:** 4:3

> A black-and-white engraved technical diagram in 1890s style showing a
> flat unfolded cardboard net/pattern for a rectangular box: four faces in
> a row with dashed fold lines between them, one small glue tab at the
> seam, and folded-in base flaps at top and bottom. Labeled FOLD LINE,
> GLUE SEAM, BASE FLAP with fine leader lines. Antique engraving line
> quality, cream aged paper, no color, no photorealism.

## fig-bellows-reservoir — *the-wind-system* chapter
**Caption:** A hinged-top accordion bellows feeding a weighted reservoir
box
**Aspect ratio:** 4:3

> A black-and-white engraved cutaway technical diagram, 1880s pipe-organ
> treatise style, showing a hinged accordion-fold bellows connected by a
> feed pipe to a weighted hinged-top reservoir box, with a small relief
> valve marked. Labeled BELLOWS, FEED, RESERVOIR, WEIGHT, RELIEF VALVE
> with fine leader lines, cross-hatched shading for the accordion folds,
> antique steel-engraving line quality, cream background, no color.

## fig-crank-flywheel — *the-drivetrain* chapter
**Caption:** Hand crank, crankshaft, flywheel and drive pulley, with worm
gear to the barrel/roll
**Aspect ratio:** 4:3

> A black-and-white engraved technical diagram, 1890s mechanical treatise
> style, showing a hand crank turning a crankshaft connected to a large
> flywheel disc and a worm gear meshing with a roll/barrel drive gear.
> Labeled HAND CRANK, CRANKSHAFT, FLYWHEEL, WORM GEAR, ROLL DRIVE with
> fine leader lines, cross-hatched metal shading, antique engraving line
> quality, cream aged-paper background, no color.

## fig-case-exploded — *the-case-and-base* chapter
**Caption:** Exploded view of the case: base, side panels, front, back,
pressure-box lid, pipe bay
**Aspect ratio:** 4:3

> A black-and-white engraved exploded-view technical diagram, 1890s
> craftsman's manual style, showing a simple rectangular organ case
> separated into its component panels floating apart along a central
> axis: base, two side panels, front panel, back panel, and a separate
> pressure-box lid, with a row of pipes visible in the pipe bay. Labeled
> with fine leader lines, cross-hatched wood-grain shading, antique
> engraving line quality, cream background, no color.

## fig-roll-and-spool — *the-music* chapter
**Caption:** A paper/plastic roll wound on a spool, with the hole-pattern
visible and a tracker bar below
**Aspect ratio:** 4:3

> A black-and-white engraved technical diagram, 1900s self-playing-
> instrument treatise style, showing a music roll wound on a two-disc
> spool with a visible row of punched holes, passing over a tracker bar
> with small labeled pins beneath it. Labeled SPOOL, ROLL, HOLE PATTERN,
> TRACKER BAR with fine leader lines, antique engraving line quality,
> cream aged-paper background, no color.

## fig-tuning-jig — *tuning-and-verification* chapter
**Caption:** A pipe held in a simple jig with a constant air supply and a
hand pump or bucket
**Aspect ratio:** 4:3

> A black-and-white engraved instructional diagram, 1890s craftsman's
> manual style, showing a single organ pipe clamped upright in a simple
> wooden jig, fed by a flexible hose from a hand bellows or a weighted
> bucket arrangement, with a figure's hand shown adjusting a tuning screw
> at the pipe's cap. Labeled JIG, PIPE, AIR SUPPLY, TUNING SCREW with fine
> leader lines, antique engraving line quality, cream background, no
> color.

## fig-title-plate — *front-matter* — **COVERED, not needed**
Superseded by `book/print-room/svg/manual/01-title.svg` plus the case,
engravings and silhouette ornament sets already in `book/print-room/`.
No AI generation needed for this one.

## fig-chapter-opener — *preface* — **COVERED, not needed**
Superseded by `book/print-room/svg/manual/02-chapter.svg` and the 26
framed-capital initials in `book/print-room/svg/initials/`. No AI
generation needed for this one.
