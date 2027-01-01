# The Barrelwright Manual — book source

This directory holds the source for an illustrated PDF eBook documenting
the Barrelwright project, built from plain Markdown chapter files.

## Structure

- `manifest.json` — the single source of truth for chapter **order**.
  Chapters are identified by descriptive slugs, not numbers, specifically so
  inserting a new chapter anywhere in the book is a one-line edit to this
  file's `chapters` array, never a rename of every file after it.
- `chapters/*.md` — one Markdown file per chapter. Plain Markdown, one
  `# Chapter Title` heading at the top, standard Markdown image syntax for
  figures: `![caption](../images/fig-some-name.png)`.
- `images/` — illustrations. Most don't exist yet — see
  `images/NEEDED-IMAGES.md` and `.csv` for the full shot list with
  generation prompts styled to match 1870s–1910s engraved organ-building
  plates. **A missing image is not an error**: `build.py` renders a visible
  `[MISSING FIGURE]` block with the caption and expected path instead of
  silently skipping it or breaking the build, so gaps are obvious to both a
  reader and whoever's filling them in next.
- `build.py` — combines every chapter (in manifest order) into one Markdown
  file, then calls `pandoc` to produce a PDF with a table of contents. Run
  `python3 book/build.py --md-only` to skip the PDF step (useful for a
  quick read-through or if pandoc isn't installed) or `python3
  book/build.py` for the full PDF.
- `build/` — generated output (git-ignored): the combined Markdown and the
  final PDF.

## Adding a chapter

1. Write `chapters/your-new-chapter.md` — one `# Heading`, plain Markdown,
   cite sources the same way the rest of the book does (see
   `chapters/appendix-further-reading.md` for the citation-key convention).
2. Add `{ "id": "your-new-chapter", "file": "chapters/your-new-chapter.md" }`
   to `manifest.json`'s `chapters` array, wherever in the reading order it
   belongs.
3. Run `python3 book/build.py --md-only` and check the combined file reads
   right, then `python3 book/build.py` for a full PDF rebuild.

## The print-room toolkit

`print-room/` is a separate vector illustration/print toolkit ("the Organ
Print Room") contributed directly as real, editable SVG: title pages,
chapter openers with illuminated capitals, decorative borders/corners/
rosettes/flourishes, case and pipe ornament families, through-cut grille
patterns, and a pipe-label generator — MIT/OFL-licensed, credited sources
in its own `print-room/README.md` and mirrored in
`docs/research/sources.md`. Open `print-room/Organ-Print-Room.html`
locally to use it (no install, no network). It covers **decoration**; it
explicitly does not cover labeled mechanical/technical diagrams (pipe
cross-sections, bellows cutaways, exploded views) — those still go through
`images/NEEDED-IMAGES.csv`/`.md`.

## Requesting an illustration

Add a row to `images/NEEDED-IMAGES.csv` (and the matching entry in
`NEEDED-IMAGES.md` if you want the full prompt text readable without a
spreadsheet), then reference it from the chapter with standard Markdown
image syntax at the path you gave it. The build will show a placeholder
until the file actually exists at that path.
