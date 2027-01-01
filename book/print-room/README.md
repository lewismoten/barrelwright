# The Organ Print Room

Open **Organ-Print-Room.html** locally. It needs no network or installations. The same workshop is available as index.html with the files in src. Run node build.cjs in this directory to rebuild the single file and SVG library.

## Two companion booklets

These are original period-inspired templates, not historical facsimiles or construction plans. The sample instrument is a small hand-cranked paper-roll organ. The manual keeps the familiar barrel organ title for this project. For a pinned-cylinder instrument, change the title or captions as appropriate and replace the paper-roll plate and tracker references.

The page size is 6 × 8.4 inches (152.4 × 213.36 mm). Use single pages at actual size, then impose them for your printer. The outer frame is close to the trim. Allow larger margins when printing on a home printer.

- **svg/manual** contains the title, chapter opener, illustrated plate, twenty-line register, notes and procedure master. Start a chapter with a framed capital, keep the illustration with its italic caption and use Roman numerals for successive operations.
- **svg/catalog** contains a companion title, featured model, roll table, parts list, order sheet and five-selection record. Duplicate the last page for each roll. Quote its number, compatible scale and instrument on the order.
- **editable** contains the same pages with live text. Install the included Bodoni Moda and Cormorant Garamond fonts first. The shaded headline and illuminated capitals use outlines. For significant edits adjust or remove textLength on the affected text elements. Update running page numbers after duplication. The paths in svg need no fonts.
- **glyphs** contains individual A–Z, a–z and 0–9 outlines in four treatments. The Circus treatment adds a double impression to Bodoni Moda. The workshop also sets custom lettering using the included character outlines. Unsupported characters become question marks. **svg/initials** contains 26 framed capitals.
- **svg/engravings** and **svg/silhouettes** are original generated spot illustrations traced into editable curves. Printed perforations are illustrative marks only. The illustrations are not mechanical diagrams. Use the borders, corners, rules, rosettes and flourishes alone or together. Paper and wood backgrounds are for display only.

## Case and pipe marks

Each of six families has a lid panel, cheek, apron, narrow pipe motif and crank surround in **svg/case**. The names identify sets, so each part may be mixed independently. **examples** shows six possible fronts. In the workshop choose a cheek, apron or pipe and click See assembled front. This is a composition study. The selector exports one ornament at a time with its own physical width. The crank rosette has an unprinted center, not a drilling guide.

Use these graphics as a single paint or surface engraving layer. For engraving, render strokes as well as fills. If importing into a path-only editor, expand strokes and merge overlapping ink where necessary. Do not through-cut decorative artwork. Fine hatching works better at larger sizes. Keep mouths, seams, windways and moving parts clear.

**Pipe marks** expects a list in your own tracker order. Use scientific pitch notation with octave, for example F#3 or Bb3. Both the compact foot mark and the longer back mark carry the same scale ID, pitch and channel. A20 is a placeholder scale ID. The five-note example is fictional and deliberately incomplete. Do not assume a universal 20-note order. The register should say which end you counted from and whether you looked from above or beneath. Use a dash for a missing pipe. Keep an identical record with the instrument. Use a separate ID per rank if necessary.

- Back format measures 18 × 40 mm. Bottom format measures 14 × 12 mm. Sheets have 3 mm between labels. Resize for your stock. Use the back alone if the bottom contains an inlet or has too little space.
- Blank sheets number 20 positions. Paste up to 96 space-, comma- or newline-separated entries. The list sets the number of labels. Use the same list for both positions.

## Openings

Only **svg/openings** is intended as through-cut artwork. Black shapes are waste. No outside rectangle is included. Use one closed contour per opening and check the tool preview for duplicate paths. The 240 × 100 mm reference area is the SVG canvas. Some software discards empty margins when importing. Use the document dimensions, not the bounding box of the holes. Scale proportionally.

| Pattern | Separate openings |
|---|---:|
| Fanlight | 27 |
| Honeycomb | 109 |
| Panpipes | 17 |
| Rose window | 33 |
| Sunburst | 23 |
| Trellis | 58 |

In the workshop the open percentage is geometric area divided by panel area. It does not predict acoustic output. A raster connectivity check at 5 pixels/mm found the listed openings with a single connected surrounding field for each. No test cuts, load checks or acoustic measurements have been made. Check bridge widths, grain, material thickness, blade or cutter radius, kerf, edge clearances and mounting points at the final size. Prototype on scrap. Check for conflicts behind each opening. Choose a different location if the panel encloses a pressurized space.

## Design references and credits

- [Smithsonian, Dumont-Noirtin barrel organ](https://americanhistory.si.edu/collections/object/nmah_605769)
- [Smithsonian, numbered roll 4067](https://www.si.edu/es/object/celestina-or-mandolina-music-roll-4067%3Anmah_607722)
- [John Moran, hand-crank organ with fretwork and floral marquetry](https://www.johnmoran.com/auction-lot/a-hand-crank-barrel-organ_ACB468E880)
- [Melvyn's roll editor manual, scale notes](https://melright.com/busker/editor/InstructionManual.pdf#page=44)

The maker, stock and edition are examples. No museum photographs or musical works are reproduced. Font files and font-derived lettering are accompanied by the original SIL Open Font License notices in fonts.
