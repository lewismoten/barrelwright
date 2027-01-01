# Program-reader generator: test roll, manual punch template, spool/box

What actually got built this session for the program-reader/roll subsystem
designed in `05-program-readers-and-roll-options.md`, plus a real first
example tune end to end. The full **website roll composer** (pick songs,
see running duration budget, preview in-browser, generate) is explicitly
**not** part of this — see "Not this task's scope" below.

## What's built

`tools/program_reader/` mirrors `tools/pipe_scale/`'s shape: config
dataclasses in, SVG/JSON out, unit tests, a thin CLI — same pattern, not a
different one.

### `roll.py` — test-roll/booklet generator + manual punch template

- **`RollConfig`**: every roll geometry dimension (`roll_width_mm`,
  `hole_diameter_mm`, `margin_mm`, track-spacing tolerance, along-roll
  step/lead-in/lead-out, `mm_per_beat` for tune mode) is a dataclass field
  with a default, not a hardcoded constant anywhere downstream.
- **`JOHN_SMITH_BUSKER_COMPATIBLE_PRESET`**: `RollConfig(roll_width_mm=140,
  hole_diameter_mm=4)` — the default used unless overridden. Sourced from
  a freely-posted technical note (Wallace Venable's "Smith-20.gam" gamma
  file comment: *"Layout uses a 140 mm wide roll with 4 mm holes"*, see
  `docs/research/sources.md`), **not** from John Smith's paid plans — per
  the IP policy already established in `sources.md`, this generator does
  **not** reproduce the actual Busker tracker-bar hole-position table
  (that specific layout is the proprietary part); track positions here are
  computed fresh, evenly spaced across whatever `roll_width_mm` is
  configured.
- **`track_positions(notes, cfg)`**: lateral (x) position for each
  configured note, evenly spaced across the usable width
  (`roll_width_mm - 2*margin_mm`). The instrument's *full* note list
  defines the tracks (the tracker bar is built once for the whole scale);
  a tune only lights up a subset of them.
- **`check_track_spacing`**: warns if adjacent tracks would sit closer than
  `hole_diameter_mm + min_track_gap_mm` — i.e., the roll is too narrow or
  has too many notes for the chosen hole size, flagged before cutting
  rather than discovered as torn-together holes after.
- **`build_test_program(notes, cfg)`**: every configured note once in
  pitch order, then a handful of 2/3-note chords picked generically from
  evenly-spaced indices into the sorted note list (works for any note set,
  not just a diatonic one) — exercising the multi-note pressure check in
  `04-tuning-and-verification.md`, per `05-...md`'s "standardized test
  roll/booklet" spec.
- **`build_tune_program(full_notes, tune_notes, cfg)`**: positions a real
  tune's notes by cumulative musical beats × `cfg.mm_per_beat` — the
  "duration budget" link between musical time and physical roll length
  described in `05-...md`. Raises a clear error (not a silent skip) if a
  tune uses a pitch outside the instrument's configured scale.
- **`hole_pattern_svg`**: the cuttable SVG — roll outline, one circle per
  hole at its real (x, y), using the *existing* `tools/pipe_scale/
  svg_export.py` text/line/rect helpers for labels and borders (imported
  directly, not reimplemented) so font/stroke handling stays in one place.
- **`punch_guide_svg`**: the **manual hole-punch template** itself — a
  printed ruler down the left edge plus a crosshair at every hole's exact
  center and its note name, so a builder aligns a standard paper/leather
  hole punch by eye against a printed sheet. Per `05-...md`'s "Hole-cutting
  tooling": *this template is the generated file, not a physical jig to
  build.*
- Unit tests (`tests/test_roll.py`, 16/16 passing) verify: the documented
  140mm/4mm preset is clean of track-spacing warnings but a too-narrow roll
  correctly warns; track positions map to the right note in pitch order;
  the test program includes every note exactly once plus chords; no two
  holes ever overlap (checked both for the test roll and a tune); an
  out-of-scale tune note raises instead of silently dropping; tune-mode
  event positions follow cumulative beats exactly; and both SVG exports
  contain the expected per-hole/per-event markup.

### `spool_box.py` — spool (end discs + core) + roll storage box

- **`SpoolBoxConfig`**: material thickness, flange margin, spindle bore,
  the roll **material's own minimum bend radius**, roll-material
  thickness, box clearance, and tier (trash/hardware/makerspace, per
  `03-materials-matrix.md`'s Program-reader row) — all config fields.
- **`wound_diameter_mm`**: outer diameter of the wound roll from the
  standard rolled-stock relationship (the wound annulus's cross-sectional
  area, π/4·(D_out²−D_core²), equals unrolled length × material
  thickness) — general rolled-material geometry, not anything specific to
  this project.
- **`min_core_diameter_mm` / `check_core_bend_radius`**: the core diameter
  sets the tightest bend the roll material has to survive; this computes
  a safe minimum (2× the material's bend radius × a small safety factor)
  and separately warns if an overridden core is tighter than that — per
  `05-...md`: *"worth checking against the chosen roll material's own
  minimum-bend-radius spec before finalizing a core size, not just picking
  a size that looks right."*
- **`compute_spool` / `compute_box`**: end-disc diameter = wound diameter +
  flange margin; box interior sized to the wound diameter + clearance,
  box length to the roll width + wall thickness + clearance. Box is square
  in cross-section by construction (simplest buildable shape, not a
  cylindrical sleeve).
- **Engraving**: `label_lines(title, duration_s, note_count, roll_width_mm)`
  builds the title/duration/note-count+scale label text (e.g. "Twinkle
  Twinkle Little Star", "0:29", "20-note / 140mm") per `05-...md`'s
  "Engraving on both" spec; `spool_end_disc_svg` and `roll_box_svg` render
  it with the same dark-green engrave-text convention as pipe backs.
- **Joint style on the box reuses, not reimplements**: `roll_box_svg`
  calls `tools/pipe_scale/svg_export.py`'s existing
  `_finger_panel_outline` and `_joint_note` directly for the finger-joint
  geometry and its label — straight cut at trash/hardware tier, finger
  joint available at makerspace tier, exactly the same convention as the
  pipe panels in `08-engraving-joints-and-voicing-registration.md`.
- **The core itself**: `core_wrap_svg` generates a flat-stock tube pattern
  (a rectangle sized to the core's circumference × the roll width, rolled
  and glued at a marked overlap seam) for the trash/hardware tier; the
  part's own label notes a dowel of the same diameter is a valid
  substitute — this matches `05-...md`'s "core dowel or tube" wording
  directly, it's an either/or, not a requirement to build the wrap.
- Unit tests (`tests/test_spool_box.py`, 14/14 passing) verify: the
  wound-diameter formula matches the closed-form area relationship
  directly (not just "looks plausible"); the bend-radius check correctly
  flags a too-tight override and stays clean for a safe one; end-disc
  diameter includes the flange margin; the box's actual interior (after
  subtracting wall thickness) is always ≥ the wound roll's diameter;
  label lines format duration as `m:ss` and omit it when `None` (test-roll
  mode has no "duration"); and the box SVG's finger-joint path really is
  the shared `_finger_panel_outline` output (asserts on the actual
  `<polyline>`/joint-label text it emits), not a different shape.

### `cli.py` — ties both together

```
python3 tools/program_reader/cli.py test-roll <organ-config.json> --out <dir> [--tier trash|hardware|makerspace]
python3 tools/program_reader/cli.py tune <organ-config.json> <tune.json> --out <dir> [--tier ...] [--box-joint-style straight|finger]
```
Writes `hole_pattern.svg`, `punch_guide.svg`, `program.json` (the roll/
booklet) and `spool_end_disc.svg`, `spool_core_wrap.svg`, `roll_box.svg`,
`spool_box_spec.json` (the spool+box) into `--out`. Box joint style
defaults to finger at the makerspace tier, straight otherwise (overridable
either way). Printed warnings surface track-spacing and core-bend-radius
issues instead of silently generating an unbuildable part.

**Run this session** against both existing example configs and committed
under `generated/rolls/`:
- `generated/rolls/20-note-cardboard/test-roll/` — the standardized test
  roll for the 20-note-cardboard config (trash tier): 23 events (20 single
  notes + 3 chords), 28 holes total, 412mm roll length, 0 overlap/spacing
  warnings.
- `generated/rolls/20-note-cardboard/twinkle-twinkle/` — the real example
  tune below, trash tier, straight-cut box.
- `generated/rolls/20-note-laser-plywood/twinkle-twinkle/` — the same
  tune against the laser/plywood config, makerspace tier: confirmed the
  generated `roll_box.svg` actually contains finger-joint `<polyline>`
  geometry and the "finger joint — 3mm material..." label, not a silent
  fallback to straight cuts.

## A real example tune, end to end

`tools/program_reader/tunes/twinkle_twinkle_little_star.json` — the
melody known in English as "Twinkle, Twinkle, Little Star," set to the
French tune "Ah! vous dirai-je, maman."

- **Source / license, verified this session** (full citation list in the
  tune file's own `sources_checked` and in `docs/research/sources.md`):
  the melody was first published without words in 1761 in *Les
  Amusements d'une Heure et Demy*, a French instrumental collection
  attributed to Boüin; its composer is unidentified/anonymous
  (Britannica's "Ah, vous dirai-je, Maman" and "Did Mozart write Twinkle
  Twinkle" articles both confirm this explicitly, including that Mozart's
  well-known K.265/300e variations, c.1780–82, are variations *on* the
  tune, not its origin). **Public domain**: an anonymous folk tune first
  printed in 1761 is more than 260 years past any possible copyright term
  in any jurisdiction, and has no identifiable living or recent author to
  begin with.
- **The note sequence in the JSON is this project's own transcription**
  of the tune's well-known scale-degree pattern (not copied from any one
  modern edition/typeset arrangement's engraving — `05-...md`'s sourcing
  policy explicitly flags that an *arrangement* of a PD tune can carry its
  own separate copyright even when the tune itself can't, so the rule
  applied here is: use the tune, write our own transcription), kept in C
  major using only the natural notes (C, D, E, F, G, A) so it fits the
  existing `20-note-cardboard` / `20-note-laser-plywood` example configs
  with zero accidentals — no config change needed to play it.
- 42 notes, 28.8 seconds at 100bpm, generates cleanly against both example
  configs with no track-spacing or hole-overlap warnings (see the
  `generated/rolls/` outputs above).

## Not this task's scope (still design-only / future work)

- **The website roll composer** — pick songs, see a running length against
  the roll's physical budget, preview the whole arrangement in-browser,
  then generate the punch file + matching spool/box — is fully designed in
  `05-program-readers-and-roll-options.md`'s "The website roll composer"
  section but **deliberately not touched this session**. Per this task's
  own scope note, `viewer/` was off-limits this session (a sibling agent
  was concurrently editing `viewer/app.js`), so wiring this generator into
  the viewer/website composer is a deferred follow-up, not a decision that
  it isn't needed.
- **A curated library of several tunes** — only one example tune exists so
  far (`twinkle_twinkle_little_star.json`); `05-...md`'s public-domain
  sourcing policy (Mutopia/IMSLP/MuseScore PD filter, verify the specific
  edition's license, not just the tune's age) applies to any future
  additions the same way it was applied here.
- **The semi-automated hole-punch add-on device** (stepper feed + solenoid
  punch) — still explicitly a future sub-project per `05-...md`, this
  generator's `punch_guide.svg` only supports the manual-punch tier.
- **3D/real nozzle, collar, or core geometry** — `core_wrap_svg` is a flat
  footprint only (a rolled flat-stock tube), same caveat already flagged
  for the pipe generator's hose-collar part in `08-...md`; a true 3D
  spool/core model needs the still-nonexistent STL exporter.
