# Progress

Updated as work actually lands — not a roadmap, a status.

## Done (built, run, and verified this session)

- [x] Repo created on GitHub (`lewismoten/barrelwright`, working codename —
      not yet confirmed with Lewis).
- [x] IP/attribution policy established: nothing in this repo derives from
      any paid/proprietary plan set; physics and free sources only
      (`docs/research/sources.md`).
- [x] Research: precedents/history, pipe acoustics & scaling math, wind
      system (bellows/reservoir), self-playing organs & related mechanisms,
      and documented failure modes/lessons from public builder forums
      (5 files in `docs/research/`).
- [x] Design docs: overview/goals, configuration model, 16 build stages with
      per-stage test/jig, materials matrix (free/thrift, hardware,
      makerspace tiers per part), tuning & verification procedure
      (5 files in `docs/design/`).
- [x] Two jig designs written up: tuning jig, constant-pressure test rig
      (`jigs/`).
- [x] JSON Schema for the organ config + 3 example configs (cardboard,
      laser+plywood, MIDI).
- [x] `tools/pipe_scale`: real acoustics-based pipe scaling (open/stopped
      pipe resonance, geometric width scale, mouth/cut-up/foot-bore
      derivation) — **8/8 unit tests passing**, verified against the pitch
      formula directly.
- [x] `tools/pipe_scale/svg_export.py` + `cli.py`: generates a cut-list CSV,
      `pipes.json`, and a cuttable SVG per pipe (4 panels + foot + cap) —
      **run against all 3 example configs, output committed under
      `generated/pipes/`** and spot-checked by hand (A3 stopped pipe's SVG
      geometry, cut-up line position, and feed-bore box all correct).

- [x] Design doc: program-reader/roll options — paper-roll length limits and
      sourcing, accordion-fold-booklet alternative, tracker-bar feed-through
      sealing (why it doesn't need to be airtight), MIDI controller hardware
      tiers (Arduino/Pico + shift registers, optional Pi Zero for SD/
      Bluetooth), clear acrylic pressure box as a supported build option,
      test-roll/booklet requirement, public-domain-only accompaniment
      sourcing policy, preview-before-cut requirement, and manual-vs-
      automated hole-punch tooling tiers (`docs/design/05-program-readers-
      and-roll-options.md`).
- [x] Design doc: pipe tuning mechanisms — chose a captive leadscrew
      (screw-driven stopper/slide) as the default tuning mechanism for both
      pipe types specifically because friction-only stoppers/slides are
      documented to drift (and drift in a known, predictable direction) and
      a constantly-vibrating hand-cranked instrument is a harder case than
      the stationary organs that technique was documented on
      (`docs/design/06-pipe-tuning-mechanisms.md`).
- [x] Pipe build stage (`docs/design/02-build-stages.md`) and the tuning jig
      (`jigs/tuning-jig.md`) rewritten to describe turning the captive
      leadscrew (both pipe types), not tapping/sliding a friction part —
      trash-tier friction fallback still documented but clearly labeled as
      the lower tier with known sharpening drift.
- [x] "Tuning mechanism" row added to `docs/design/03-materials-matrix.md`
      (trash: scavenged screw/bolt + wing nut or threaded wood dowel;
      hardware: hardware-store bolt/wing-nut + fixed blocks; makerspace:
      3D-printed leadscrew nut/carriage).
- [x] Three.js viewer scaffolded (`viewer/`, static site, three.js +
      OrbitControls via CDN import map, no build step) — loads
      `generated/pipes/*/pipes.json` (dropdown over a generated manifest,
      `viewer/generate_manifest.py`), renders each pipe as a box sized to
      its real width/depth/total_length, orbit/pan/zoom works, and
      clicking a pipe plays its `frequency_hz` as a WebAudio sine tone —
      **actually loaded in a real browser this session and verified**:
      all 3 example configs render with the correct pipe count and the
      expected stopped→open step shape, config switching rebuilds the
      scene correctly, and a clicked pipe's status line matches its real
      `pipes.json` data (checked C5/MIDI 72, 523.251 Hz, open, 369.13mm).
      Stage-visibility panel has one working toggle (Pipes) and four
      explicitly-disabled TODO rows (pressure box, bellows/reservoir,
      case/panels, crank/drive train) — no fake geometry for stages with
      no generator yet. Only a single-pipe click preview so far, not a
      full tune/roll player (that's still open, see below).
- [x] Live in-browser single-pipe SVG generator (`viewer/pipe_scale.js`,
      `viewer/svg_export.js`, `viewer/generator.js`, wired into
      `viewer/index.html`) — ported `tools/pipe_scale`'s physics and panel
      layout to plain JS (no build step), added a note/body-material/
      lip-material control panel that regenerates the SVG live with a
      Blob-based download button, no server round-trip. Body material
      (trash/hardware/makerspace) changes kerf + a documented joint
      allowance (box-joint finger width = material thickness is a standard
      rule of thumb, not project-specific); lip material (separate from
      body — the languid/upper-lip edge) applies a clearly-labeled rough
      cut-up adjustment (+0%/+7%/+15%), explicitly flagged as an engineering
      assumption, not a sourced constant, still subject to real voicing via
      the tuning jig. **Verified this session in a real browser**: note/
      body/lip changes recompute the summary and SVG live, and JS-computed
      values cross-checked against the Python physics for the same note
      (C4/MIDI 60 stopped: width 56.86mm, cut-up 14.22mm at factor 1x
      matching the Python cutlist's 14.21mm to within Python-vs-JS
      rounding; panel width correctly grew to 60.01mm under the
      makerspace/kerf+tab settings and 59.86mm under trash-tier settings);
      download button's anchor-click path confirmed firing. Documented in
      `docs/design/05-program-readers-and-roll-options.md`'s "Live
      in-browser single-pipe SVG generator" section and `viewer/README.md`.
      The Python CLI (`tools/pipe_scale/cli.py`) is unchanged and remains
      the batch/offline path for a full rank at once.

- [x] Design doc: bent/mitered pipes (30°/45°/60°/90°) for a compact case —
      acoustic-shortening physics (adapted from a published acoustics
      paper, clearly labeled as an approximation pending real-world
      verification), two-shallow-bends-beat-one-sharp-bend as the default,
      an internal deflector wedge at each miter, and rules keeping the
      tuning mechanism and the mouth/foot/windway segment always outside
      any bend, plus a demountable (not glued) miter joint so a bent pipe
      still comes apart into straight, individually-removable segments
      (`docs/design/07-bent-pipes-compact-footprint.md`).
- [x] Browser-based tuner (`viewer/tuner.js`, wired into
      `viewer/index.html`, shared target via `viewer/target_pipe.js` and
      the shared oscillator in `viewer/audio_preview.js`) — implements
      `docs/design/04-tuning-and-verification.md`'s pitch-verification
      procedure and `jigs/tuning-jig.md` as a browser tool: an explicit
      "Play reference tone" button, plus a mic-based live pitch detector
      (dependency-free autocorrelation/ACF on an `AnalyserNode` buffer,
      throttled to every 3rd animation frame) showing detected Hz, nearest
      note, and cents sharp/flat from the currently selected target pipe.
      Mic access is gated behind an explicit "Start tuner" button, never
      requested on page load. **Verified this session**: the ACF detector
      tested standalone in Node against synthetic sine waves across the
      pipe range (82–1047 Hz) was accurate to within 0.2% of true frequency
      (≈0.2–3.1 cents) in every case, with silence correctly reported as
      "no pitch detected"; end-to-end in a real browser, target-sharing
      between the 3D view/generator panel works, "Play reference tone"
      fires cleanly, and "Start tuner" correctly requests `getUserMedia`
      and surfaces a clean, specific error when no mic hardware exists
      (the sandboxed test browser has none — exercising the live-mic path
      itself needs a real microphone on a real machine, which is expected
      and outside what this session's automated browser could provide; the
      detector's correctness is verified separately, above). Documented in
      `docs/design/05-program-readers-and-roll-options.md`'s "Browser-based
      tuner" section and `viewer/README.md`.
- [x] Jig addition: water-sealed bucket "gasometer" tier for
      `jigs/test-pressure-rig.md`, the same principle as the ancient
      Hydraulis water organ (Hero of Alexandria) — pressure set purely by
      weight ÷ area (same formula as the weighted-reservoir math), can't
      overshoot pressure, needs no pump for a single test, with a
      documented two-bucket-tandem option for sustained supply and an
      optional Bernoulli "trompe" self-refilling variant. Cross-linked from
      `docs/research/04-self-playing-organs-and-related-mechanisms.md`.

- [x] `docs/design/08-engraving-joints-and-voicing-registration.md`
      implemented in both generators (`tools/pipe_scale/svg_export.py` +
      `cli.py`, `viewer/svg_export.js` + `viewer/generator.js` +
      `viewer/pipe_scale.js`):
      - **"Solid boxes" bug investigated, not reproduced**: checked
        `svg_export.py`'s `_rect` and `svg_export.js`'s `rect()` — both
        already emit `fill="none"` with a red stroke for every panel, and
        re-checked the already-committed `generated/pipes/*/svg/*.svg`
        output plus a live browser render of `viewer/index.html`'s
        generator panel (screenshot inspected directly): panels render as
        outline-only rectangles, no filled boxes anywhere. No code change
        was needed for the fix itself; added
        `test_svg_panels_are_outline_only_no_fill` as a regression guard so
        this can't silently break later.
      - **Four engrave layers**, each toggleable (`EngraveOptions` in
        Python, plain object + four checkboxes in the viewer UI), default
        on/on/on/off exactly as specced: Helmholtz dot-notation note+octave
        on the foot panel (combining-diacritic dots above/below the letter,
        reference octave 4), optional decorative front flourish (off by
        default), full ID (note/MIDI/frequency/open-or-stopped) on the
        back, and inside-edge index letters (A/B/C/D) at all four
        panel-to-panel joints.
      - **Joint style**: straight (butt) cut, the default, or finger/box
        joint (`JointOptions`/polyline tab geometry) — odd finger count per
        edge (`finger_count_for_edge`), kerf/2 tab-grow + slot-shrink
        compensation per shoulder. Finger joints only actually apply at the
        makerspace material tier; `cli.py` falls back to straight and
        prints a note if requested without a makerspace part, and the
        viewer disables/resets the joint-style control for non-makerspace
        body material.
      - **Voicing registration**: a languid-register rabbet drawn on the
        foot panel sized to a configurable `languid_thickness_mm`
        (`ScaleConfig`/`cfg.languid_thickness_mm`, default 1.5mm); a new
        `PipeSpec.windway_gap_mm` computed from the pipe's own cut-up
        (`windway_gap_for_pipe`/`windwayGapForPipe`) backing a standalone
        windway-gap-shim SVG part (`windway_shim_svg`/`windwayShimSvg`);
        and a hose-collar SVG sized to the pipe's own `foot_bore_mm`
        (`hose_collar_svg`/`hoseCollarSvg`) — **explicitly labeled a flat
        profile/footprint only, in the generated SVG's own text and in
        this note**, since real 3D nozzle geometry (the angled barb into
        the foot chamber) needs an STL exporter, which does not exist in
        this repo yet (see "STL export" below, still not started). The
        viewer's download button now also downloads the matching
        windway-shim and hose-collar SVGs alongside the main panel file;
        the CLI writes them to a new `parts/` subdirectory.
      - **Verified**: `python3 tools/pipe_scale/tests/test_scale.py` —
        16/16 passing (8 new tests covering outline-only rects, Helmholtz
        labels, engrave-option defaults/toggles, finger-joint count/kerf
        compensation, windway-gap clamping, and the two new part SVGs).
        Regenerated both the cardboard and laser-plywood example configs
        with `cli.py` (straight and finger joint styles respectively) and
        spot-checked the SVG markup by hand (rects/polylines/text as
        expected, joint letters placed, rabbet box present). Loaded
        `viewer/index.html` in a real browser, switched body material to
        makerspace + joint style to finger, and visually confirmed (via
        screenshot) finger-jointed outlines, the green languid rabbet, the
        Helmholtz-dot foot label, and the green back-panel ID text — all
        outline/line-only, no solid fills.

- [x] Research: builder success factors beyond the existing failure-modes
      file — beginner failure points from other COAA journal builder logs
      and Busker Organ Forum threads not already quoted (bellows-stiffener
      placement, windway-debris as the real cause of "windy" pipes, a
      shallow-saw-kerf drilling-alignment trick, why a solo test pipe sounds
      underwhelming, resist-improvising-mid-build advice); a closer look at
      bellows/valve gasket material (leather vs. rubberized cloth vs.
      synthetic cloth, sourceability/repairability/adhesive-compatibility
      tradeoffs) aimed at the still-unstarted wind-system generator work;
      what the much larger pipe-organ and player-piano restoration
      communities' public troubleshooting material adds (dead-note
      scoping-before-diagnosis, a symptom→cause→fix voicing table, a
      "listen in order" rank-check heuristic, and a valve-porosity
      trade-off that corrects a naive "always maximize airtightness"
      assumption); a set of free household-tool QC checks per stage
      (playing-card/loyalty-card feeler gauges, a cheap digital caliper,
      windway-debris blow-test, soap-bubble leak test as a second method
      alongside the existing ear-tube technique); and a build-order
      finding, backed by five independent sources, that a first-time
      builder should voice at least one throwaway pipe on a simple/improvised
      wind supply **before** starting the real stage-1 pipe build, since
      voicing is simultaneously the hardest by-ear skill in the project and
      the cheapest part to get wrong and redo
      (`docs/research/07-builder-success-factors.md`). Cross-referenced and
      added a "recommended validation-first order" note to
      `docs/design/02-build-stages.md`'s overview (no change to the
      permanent stage ordering itself). All claims cited in
      `docs/research/sources.md`'s new "Builder success factors" section,
      free/public sources only, consistent with the existing IP policy.

- [x] Case/panels/base generator (`tools/case_layout/layout.py` + `cli.py`
      + `svg_export.py`) — computes the pipe-bay layout from a real
      `pipes.json`, grouping contiguous stopped/open runs into a **stepped**
      bay (each run gets its own height allowance) specifically as the
      answer to the stopped→open sounding-length-step open question logged
      below: run against all 3 example configs' generated `pipes.json`
      files, the resulting `height_step_mm` was 113.99mm (20-note-cardboard,
      hardware/trash tiers), 111.47mm (20-note-laser-plywood, makerspace
      tier), and 22.52mm (26-note-midi) — confirmed non-zero and
      tier-appropriate, not flattened away. Panel set: base, 2 sides,
      front, back, plus a separate pressure-box lid (the pressure-box bay
      itself is a documented placeholder footprint — that generator doesn't
      exist yet). A structural center-brace check adapts a 40:1
      span:thickness ratio from general plywood shelf-span practice (cited
      in `docs/design/11-case-and-base-generator.md` and
      `docs/research/sources.md`, explicitly flagged as adapted general
      guidance, not a case-specific calculation) — every example config's
      width-spanning panels (base/front/back) correctly trip this at every
      tier for an 850-1000mm-wide case, which the doc explains is expected
      and names the fix (a center divider/rib). Joint/engrave geometry is
      **reused directly from** `tools/pipe_scale/svg_export.py` (finger-
      joint tab math, index-letter convention), not reimplemented, per the
      task's "consistent builder experience" requirement. An optional
      motor-mount plate generates only on request, filename-suffixed
      `_OPTIONAL`, and verified (test + a real generated SVG) to never
      change the required case dimensions. **Verified this session**: 22/22
      unit tests passing (`tools/case_layout/tests/test_layout.py` —
      covers bend-driven height reduction via a forward-looking
      `bend_angle_deg`/`bend_position_mm` pipe-dict field ahead of
      `tools/pipe_scale`'s not-yet-built bend support, stepped-bay
      grouping, bay growth with pipe count and pipe size, the brace
      threshold, motor-mount additivity, and the two dry-fit checks below);
      CLI actually run against all 3 example configs' real `pipes.json` at
      trash/hardware/makerspace tiers (`generated/case/`), output
      hand-spot-checked (finger-joint polyline present at the makerspace
      tier, screw-pilot-mark circles at the hardware tier, brace-warning
      text and dashed centerline on every oversized panel, the motor-mount
      SVG's `_OPTIONAL` label). Dry-fit jig per
      `docs/design/02-build-stages.md` stage 13's own test:
      `verify_square` (standard equal-diagonals carpentry check) and
      `verify_pipe_bay_fits_all` (walks every real pipe, flags any that
      doesn't fit its assigned bay region, by name and by how much) —
      both unit-tested including a deliberately-oversized-pipe regression
      case. Strap-carry vs small-cart base **design choice only** (both
      share the same case per `docs/design/02-build-stages.md` stage 14;
      no mounting-point geometry added to the generator yet), backed by
      three real busker/barrel-organ references newly added to
      `docs/research/sources.md` (Dean Organ Builders' strap-carried busker
      organ, COAA #43's 12lb bauchorgel with neck strap + screwed-not-glued
      cart frame, melright.com's bolted/pinned box-cart). **Explicitly
      deferred, not forgotten**: viewer wiring for this stage (a sibling
      agent was editing `viewer/app.js` concurrently this session, so this
      task's scope stayed in `tools/`, `docs/`, `generated/` per the task
      brief — `viewer/index.html` already has a "case/panels" TODO stage
      row waiting for this), real pressure-box dimensions (placeholder
      until that generator exists), the strap/cart-mount generator itself
      (stage 14), and crank-side clearance integration (depends on the
      not-yet-built crankshaft stage). Documented in
      `docs/design/11-case-and-base-generator.md`.

- [x] Wind-system generator (`tools/wind_system/sizing.py` + `svg_export.py`
      + `cli.py`) — the bellows/reservoir/pressure-box sizing script that
      was previously just a manual calculation in
      `docs/research/03-wind-system-bellows-reservoir.md`. Real fluid-
      dynamics sizing, not guessed dimensions: per-pipe flow rate from a
      Bernoulli jet velocity through the pipe's own windway opening (reusing
      `mouth_width_mm`/`windway_gap_mm` straight from `tools/pipe_scale`,
      not a second bore model), worst-case-chord selection that picks the
      N highest-flow (i.e. deepest/largest-bore) pipes rather than any N
      pipes, bellows displacement-per-stroke and reservoir buffer-volume
      formulas derived from a feeder-phase/revolution-period model (both
      `crank_rpm` and `feeder_count` are exposed, labeled assumptions, not
      hardcoded), plus the research doc's reservoir-resonance and weighted-
      top-load formulas as sanity checks/derived outputs. **Verified this
      session**: `tools/wind_system/tests/test_sizing.py` — 18/18 passing,
      including the exact sanity checks the task asked for (doubling the
      windway gap or mouth width exactly doubles per-pipe flow; 5 identical
      simultaneous pipes need exactly 5x the reservoir buffer of 1; a
      slower crank needs a bigger per-stroke displacement but a smaller
      reservoir needs a faster one — both directions checked) plus a full
      run against the real `20-note-cardboard` example config. SVG
      generator (`tools/wind_system/svg_export.py`) produces real cuttable
      flat-pattern cut files at all three material tiers (trash: layered
      cardboard + cloth-hinge gusset; hardware: plywood + rubberized-cloth/
      vinyl gusset; makerspace: laser-cut plywood/acrylic + rubber/silicone
      bladder option) — **`tools/wind_system/tests/test_svg_export.py`,
      8/8 passing**, covering layout scaling with sizing inputs and SVG
      content (board/gusset/valve labels, relief-valve + weight figures,
      per-pipe feed-hole labels). CLI run against all 3 example configs,
      output committed under `generated/wind_system/<config>/` (cardboard
      and MIDI configs at the trash tier, laser-plywood config at the
      makerspace tier) — spot-checked by loading the generated SVGs in a
      real browser (screenshot-verified: bellows top/bottom boards + inlet
      valve + trapezoidal gusset with fold lines; reservoir's six panels
      including the lid's relief-valve marker; pressure box's six panels
      with per-note feed holes and the inspection window), not just
      checked as text. Documented in full in
      `docs/design/09-wind-system-generator.md`, including a step-by-step
      test/jig procedure that ties the generated `wind_sizing.json` numbers
      directly to `jigs/test-pressure-rig.md`'s manometer/gasometer
      methods as the real pass/fail acceptance test for an assembled
      bellows+reservoir. **Not done this session** (explicitly out of
      scope per the task's own priority order): wiring real bellows/
      reservoir/pressure-box geometry into `viewer/app.js`'s disabled
      stage-toggle checkboxes — lowest priority in the task brief and
      skipped to avoid touching a file sibling agents were concurrently
      editing this session; the viewer's TODO rows for these stages are
      unchanged and still accurate (no generator was wired in).

- [x] Crank/drivetrain research + generator
      (`docs/research/06-crank-drivetrain-and-speed-regulation.md`,
      `tools/drivetrain/`) — researched how real hand-cranked barrel/street
      organs actually hold tempo despite uneven cranking (not invented):
      Wikipedia's barrel-organ mechanism description (worm gear on the
      crankshaft turning the barrel slowly), a COAA/Stanford-hosted journal
      article on Dutch street organs ("pumped by a hand crank on a large
      fly-wheel"), a 1998 Mechanical Music Digest builder thread explaining
      flywheel energy-buffering paired with gear-ratio choice in plain
      language, and US Patent 648,193 (1900) for a centrifugal/flyball
      speed-governor patented specifically for street-pianos and barrel-
      organs — documented here as the real upgrade path beyond flywheel+
      gearing, not built. Chose **flywheel on the crankshaft + fixed gear/
      pulley reduction to the barrel** as the default mechanism, matching
      all three non-patent sources. `tools/drivetrain/sizing.py` implements
      real formulas, not arbitrary numbers: rotational inertia/energy
      storage (`I=½mr²` disc, `I≈mr²` rim/hoop, `E=½Iω²`), flywheel sizing
      against a coefficient-of-speed-fluctuation target
      (`I=ΔE/(ω²·Cs)`, cross-checked against multiple independent free
      mechanical-engineering educational sources), a pitch-wobble-to-Cs
      conversion via the standard cents formula, standard torsion-shaft
      sizing for the crankshaft diameter (`d=(16·T·SF/(π·τ_allow))^(1/3)`),
      worm-gear-ratio/tooth-count and friction-disc-clutch-capacity
      formulas. **Verified this session**: `tools/drivetrain/tests/
      test_sizing.py` — 31/31 checks passing, including the known physical
      relationships (rim flywheel needs exactly half a solid disc's mass
      for the same inertia/radius; tighter Cs and higher energy
      fluctuation both raise required inertia; higher mean speed lowers
      it; diameter scales with allowable-shear^(-1/3); clutch capacity
      equals target torque × safety factor; the cents↔Cs conversion hits
      the exact one-octave case). `tools/drivetrain/cli.py` actually run
      against the default config (`generated/drivetrain/drivetrain.json` +
      6 real SVGs: drive-disc and crank-handle at trash/hardware/
      makerspace tiers, each disc carrying a stroboscope RPM-check mark).
      The default-config run surfaced a genuine, documented design
      trade-off (written up honestly in
      `docs/design/10-drivetrain-generator.md` rather than hidden behind a
      flattering default): at hand-crank power/speed, tight speed
      uniformity from flywheel mass alone requires either a heavy or a
      large-radius flywheel (defaults land around 21kg at an 18cm rim
      radius for a deliberately loose 60-cent tolerance) — a builder
      wanting tighter control without that mass penalty should use the
      documented centrifugal-governor upgrade path instead of over-
      building the flywheel. Build-stage test/jig (verify the crankshaft/
      barrel turns at the right steady rate before any pipes are
      connected) is a phone-camera stroboscope/marked-disc RPM check,
      using free documented techniques (Tembrica's web tachometer tool,
      "RPM Meter: Stroboscope"/"Strobe Light – RPM Meter" phone apps, a
      Reddit thread confirming iPhone slow-motion accuracy against a
      commercial strobe reference) rather than an invented method — not
      yet run against real hardware (no physical prototype exists).
      **Not built this session**: the centrifugal governor part itself
      (design-doc-documented only), a connecting-rod-length/hose-barb
      generator (would need bellows-stroke geometry from the wind-system
      stage as an input — flagged as a real follow-on, not done here).

- [x] Program-reader/roll generator (`tools/program_reader/roll.py` +
      `spool_box.py` + `cli.py`) — the standardized test-roll/booklet
      generator, the manual hole-punch template, and the parametric
      spool+box, per `docs/design/05-program-readers-and-roll-options.md`.
      Every roll-geometry dimension is a `RollConfig` field; the default
      is the documented 140mm-wide/4mm-hole John-Smith-Busker-compatible
      preset (sourced from a freely-posted gamma/layout text file, not the
      paid plans — `docs/research/sources.md`), never hardcoded downstream
      of the config. `build_test_program` emits every configured note once
      in pitch order plus a few generically-picked chords; `hole_pattern_svg`
      is the cuttable pattern and `punch_guide_svg` (ruler + crosshairs) is
      the manual-punch-tier template itself, per `05-...md`'s "the template
      *is* the generated file." Spool sizing (`spool_box.py`) derives the
      wound-roll diameter from the standard rolled-stock area relationship
      and checks the core diameter against the roll material's own
      configured minimum bend radius (warns, doesn't silently clamp);
      box dimensions reuse that same wound diameter; both reuse
      `tools/pipe_scale/svg_export.py`'s existing text/line/rect helpers
      and finger-joint geometry (`_finger_panel_outline`, `_joint_note`)
      directly rather than a second implementation, and engrave title/
      duration/note-count+scale labels on the end disc and box lid.
      **Verified this session**: `tools/program_reader/tests/test_roll.py`
      (16/16) and `test_spool_box.py` (14/14) — no-overlap/track-spacing
      checks on both the documented preset and a deliberately-too-narrow
      roll, the wound-diameter formula checked against its own closed-form
      area relationship, the box's real interior (after wall thickness)
      checked ≥ the wound diameter, and the makerspace-tier box SVG
      asserted to actually contain the shared finger-joint polyline output
      (not a silent straight-cut fallback). CLI run against both existing
      example configs — `generated/rolls/20-note-cardboard/test-roll/`
      (23 events/28 holes/412mm, 0 warnings), `generated/rolls/20-note-
      cardboard/twinkle-twinkle/` (trash tier), and `generated/rolls/
      20-note-laser-plywood/twinkle-twinkle/` (makerspace tier — hand-
      confirmed the generated `roll_box.svg` actually contains finger-joint
      `<polyline>` geometry, not a fallback). One real example tune added
      end to end: `tools/program_reader/tunes/twinkle_twinkle_little_star.json`
      ("Twinkle, Twinkle, Little Star" / "Ah! vous dirai-je, maman," melody
      first published 1761, composer unknown — public domain, license
      verified against Britannica + IMSLP + a detailed print-history blog
      before adding, sources recorded in `docs/research/sources.md`; the
      MIDI note sequence is this project's own transcription of the tune's
      scale-degree pattern, not copied from any one modern edition). Full
      writeup in `docs/design/12-program-reader-generator.md`, including
      what's explicitly NOT in scope (the website roll composer, a curated
      multi-tune library, the semi-automated punch device, real 3D spool/
      core geometry — all still future work). **Explicitly deferred, not
      forgotten**: wiring this into `viewer/` (a sibling agent was
      concurrently editing `viewer/app.js` this session, so this task's
      scope stayed in `tools/`, `docs/`, `generated/` per the task brief).

- [x] Cardboard/trash-tier folded-net pipe-body layout (`tools/pipe_scale/
      svg_export.py`'s `net_layout`/`pipe_net_svg`, `viewer/svg_export.js`'s
      `netLayout`/`pipeNetSvg`, wired into `tools/pipe_scale/cli.py` and
      `viewer/generator.js`) — a real fix for Lewis's build feedback that
      generating 4 separate rectangular side panels + a separate foot +
      a separate cap for cardboard is wrong (it demands sealing every
      resulting edge/corner); a real cardboard builder folds a single net
      with one glued/taped seam, the way cardboard ducts/boxes are
      actually made. Layout: front/right/back/left faces laid out in a
      row (widths from the pipe's own `width_mm`/`depth_mm`), blue dashed
      fold lines between them (not joints — one continuous piece), a
      single glue/tape seam tab (`tab_mm` = 2x the cardboard tier's
      1.5mm stock, matching the existing `BODY_MATERIALS.trash` rule of
      thumb) closing the loop, and one continuous base-flap strip below
      the whole row (half the narrower of width/depth) that folds in to
      close the bottom — replacing the separate foot block entirely. The
      foot-label (Helmholtz dot note) and the feed-bore/languid-rabbet
      features that used to live on that separate foot panel now render
      on the back face's base flap (the unfolded region that corresponds
      to "bottom and back" once folded); back-ID stays on the back face,
      unchanged. Only the single seam gets an index mark ("S" on both
      sides), not the four A/B/C/D joint letters the rigid multi-panel
      layout needs. A mandatory "SEAL THE INSIDE" note is always rendered
      on the net itself (not just in docs), cross-referencing
      `docs/design/03-materials-matrix.md`'s existing air-tightness
      section, since cardboard is porous regardless of seam count.
      Hardware/makerspace tiers are completely unaffected — they keep
      `pipe_panels_svg`/`pipePanelsSvg`'s existing multi-panel layout,
      where rigid separate panels + finger joints/rabbets genuinely make
      sense and are what `docs/design/08-...md` assumes. Per-pipe tier
      selection in `cli.py` (`body_tier_for_pipe`) reads
      `materials.pipe_body_bass` for stopped pipes and
      `materials.pipe_body_treble` for open ones (per the materials
      matrix's separate treble/bass body rows), defaulting to "trash";
      in the viewer, the existing body-material dropdown itself picks the
      layout (`generator.js` routes to `pipeNetSvg` when the selected
      body tier is "trash"). **Verified this session**: 7 new unit tests
      (`tools/pipe_scale/tests/test_scale.py`, 23/23 passing total) cover
      the net-layout math directly (total net width = 4 faces + 1 seam
      tab, total height = full pipe length + base-flap height, each fold
      line's x position, the seam tab's size) and the rendered SVG (no
      A/B/C/D joint letters, exactly 2 "S" seam marks, the seal-inside
      note always present, foot-note/back-ID correctly on the back
      face's flap/body). Regenerated the real `20-note-cardboard.json`
      example with `cli.py` — all 20 pipes (100% trash-tier pipe body in
      that config) routed to the net layout, confirmed via the CLI's own
      "20/20 pipe(s) used the cardboard folded-net layout" summary line;
      hand-inspected `060_C4.svg`'s markup (one outer cut rect, 4 fold
      lines, front mouth/windway on the front face, back ID on the back
      face, 4 base-flap rectangles, feed bore + languid rabbet + "C" foot
      note on the back face's flap, single seam tab + 2 "S" marks, the
      seal-inside text, a separate cap panel since C4 is stopped in this
      config) — every number and placement checked by hand against the
      pipe's own `pipes.json` values. Regenerated the laser-plywood
      example too (100% makerspace-tier pipe body) and confirmed it still
      produces the old finger-jointed multi-panel SVGs unchanged, proving
      the tier gating doesn't affect non-cardboard builds. Cross-checked
      the JS port directly in Node (`netLayout`/`pipeNetSvg` against the
      same pipe values) and in a real browser (viewer's generator panel,
      body material defaulted to the cardboard config's trash tier,
      `gen-preview`'s live SVG markup inspected and matches the Python
      output's geometry).

- [x] Viewer UI restructure (`viewer/index.html`) — fixed Lewis's "very,
      very confusing... we've got a tuner at the bottom?" feedback: the
      page was one long undifferentiated scroll (3D viewer, then pipe SVG
      generator, then tuner, stacked with no visual separation). Replaced
      with a tabbed app shell: a header, a 3-tab nav (3D Viewer / Part
      Generator / Tuner, each with a one-line subtitle), and one visible
      section at a time via a plain `display:none`/`display:block` CSS
      toggle driven by a small inline script (no framework, no build
      step). Every existing control, element ID, and piece of
      functionality is preserved exactly — orbit/zoom/pan, the config
      dropdown, stage-visibility toggles, note/material/joint-style/
      engrave-layer controls, the download button, and the tuner's
      play-reference/start-tuner/readout controls all still work, since
      `app.js`/`generator.js`/`tuner.js` bind to the same element IDs and
      nothing is removed from the DOM (just hidden), so switching tabs
      never loses generator or tuner state. The one real risk of this
      approach — the 3D pane being sized from its own `clientWidth`/
      `clientHeight`, which is 0 while its tab is hidden — is handled by
      dispatching a `resize` event the moment the 3D Viewer tab becomes
      active again. **Verified this session in a real browser**: loaded
      the restructured page (screenshot inspected), switched to Part
      Generator (body material, note, and the live SVG preview all
      carried over correctly, screenshot confirmed the folded-net preview
      rendering, not 4 flat rectangles), switched to Tuner (correctly
      showed the generator panel's last-picked pipe, A3/MIDI 57/220 Hz,
      as the target — state genuinely shared across tabs, not reset),
      then switched back to 3D Viewer and confirmed via CDP mouse-drag +
      screenshot that OrbitControls still rotates the scene correctly
      after the tab round-trip (no broken canvas sizing, no stuck/blank
      render). `viewer/README.md` updated to describe the tabbed layout.

- [x] Accompaniment catalog: `accompaniments/catalog.json`, 22 real
      public-domain carnival/circus/march/waltz/folk tunes with
      title/composer/year/source URL/explicit license-PD-basis per entry
      (not invented — every claim checked against Mutopia Project piece
      pages or a reliable secondary history source, cited in
      `docs/research/sources.md`). Schema note: this catalog is an
      *index* over the existing `tools/program_reader/tunes/*.json`
      shape (the sibling-built format, `{title,tempo_bpm,source,license,
      sources_checked,notes:[{midi,beats}]}`) via a `tune_file` pointer —
      it does not invent a second note-data format. 15 of the 22 entries
      have a real transcription (6 parsed programmatically with `mido`
      from downloaded Mutopia MIDI files — The Entertainer, Maple Leaf
      Rag, The Stars and Stripes Forever, The Liberty Bell March, The
      Washington Post, The Blue Danube Waltz main theme — plus 8 of this
      project's own manual transcriptions of famous folk/traditional
      tunes, plus the pre-existing Twinkle Twinkle entry); the other 7
      are metadata/PD-basis-only with no transcription yet, honestly
      flagged as such rather than padded with guessed notes. Raw source
      MIDI for the 6 Mutopia pieces kept in `accompaniments/source_midi/`
      (redistributed under their stated licenses, attributed in the
      catalog) for the harmonic analysis below.
- [x] Note-selection optimization analysis: `tools/note_optimization/
      analyze.py` (melodic + harmonic/chord-tone coverage scoring,
      pitch-class-based, parametrized scale size, default 20 to match
      the Busker standard) with **26 unit tests on the scoring logic
      itself using synthetic fixtures** (`tools/note_optimization/
      tests/test_analyze.py`, all passing) — never tested against real
      song data, per the task's own caution. Run against the real 15-tune
      sample above (3,603 melodic note events, 3,667 real chords
      extracted from both hands of the 6 Mutopia MIDI files): the
      standard 20-note Busker scale covers **68.1% melodic / 44.9%
      harmonic**; a same-size, same-register alternative built from the
      sample's actual pitch-class frequencies covers **75.2% melodic /
      49.9% harmonic** — a real but modest gain, concentrated almost
      entirely in the two ragtime pieces (the folk-tune half of the
      sample already scores 100% on the standard scale). Findings write-
      up with full methodology, honest caveats (sample-specific, not a
      universal musicological claim; 7 catalogued tunes excluded for
      lacking real transcriptions), and the recommendation (offer the
      optimized set as a clearly labeled ALTERNATIVE config, never a
      replacement, because it breaks standard-roll/tracker-hardware
      compatibility — the same compatibility value already established
      for this project) in `docs/research/08-note-selection-
      optimization.md`.

- [x] Research: mined 4 public-domain (pre-1929) organ-building books from
      archive.org's "Organ (Musical instrument) — Construction" subject
      list Lewis found — George Ashdown Audsley's *The Art of Organ-
      Building* (1905, `gri_33125010939367`) and *The Organ of the
      Twentieth Century* (1919, `organoftwentieth00auds`), John W.
      Hinton's *Practical Organ-Building* (1881, `practicalorganbu00dick_0`),
      and Edwards' *Organs and Organ Building* (1881,
      `organsorganbuild00edwa`) — by downloading each `_djvu.txt` OCR
      transcript (12,600–54,000 lines each) and grepping for voicing/
      wind-chest/bellows/reservoir/mouth/cut-up/nicking keywords rather
      than reading cover to cover, per the task's guidance. Every claim
      tied to a specific book+identifier+URL+line-number in the new
      `docs/research/09-historical-organ-building-literature.md`, with an
      explicit OCR-quality caveat section and every number either
      cross-checked against a second passage/our own `scale.py` physics or
      flagged as too OCR-garbled to trust precisely (a by-division
      wind-pressure table, one digit in a quoted period formula). Checked
      archive.org for an Audsley companion volume under a different
      identifier (`creator:"Audsley, George Ashdown"` search) — none
      exists; it's a single-item scan. Real findings, not just trivia:
      independent period confirmation of our existing 1/4 mouth cut-up
      default and sprung (not weighted) reservoir choice; a genuinely new,
      not-yet-built wind-regulation technique (the concussion-bellows, a
      small spring-loaded auxiliary bellows tapped into the wind-trunk
      near the pipes to damp fast chord-attack pressure transients faster
      than the main reservoir can); a named six-factor voicing checklist
      (our generator already computes 5 of 6 — "character of notching" is
      the one we don't model); concrete loud/soft pipe-speech
      troubleshooting (plug the foot-hole if too loud; check the throat/
      stopper if too soft); and one flagged discrepancy left unresolved
      (Dickson's 1/3 cut-up for very-low-pressure wind vs. Audsley's 1/4
      standard — recorded as an open question, not silently picked a
      winner). **Patched 4 existing docs with cross-references** rather
      than leaving findings buried in the research file:
      `docs/design/08-engraving-joints-and-voicing-registration.md`
      (nicking + a derivable languid-thickness rule, both flagged as not
      yet implemented), `docs/research/03-wind-system-bellows-reservoir.md`
      and `docs/design/09-wind-system-generator.md` (the concussion-bellows
      as a documented, sourced, not-yet-built upgrade path; Robertson's
      weighted-vs-sprung argument as corroboration), and
      `docs/research/05-known-failure-modes-and-lessons.md` (the two new
      troubleshooting branches). `docs/research/sources.md` updated with
      full citations including which of the 61 subject-list books were
      deliberately *not* mined this session (and why) for whoever
      continues this. **No formula, ratio, or config default was changed**
      based on this research — every finding is either corroboration of an
      already-independently-derived value, a documented-but-unbuilt future
      option, or explicitly flagged as too uncertain/out-of-scale to use.

- [x] **The Barrelwright Manual — remaining 13 book chapters written**
      (`book/chapters/history-and-precedents.md` through
      `book/chapters/index.md`, all already listed in
      `book/manifest.json`'s pre-existing placeholder slots, no manifest
      edit needed): history/precedents (the paid-plans problem, real
      historical precedent, the newly-added Audsley-era literature
      research, narrative not a research dump); a plain-language
      conceptual-overview chapter (air+pipe=pitch, roll/tracker reading,
      the crank's three simultaneous jobs); materials and tiers (the
      three build tiers with real tradeoffs, referencing
      `book/print-room/` for decoration); one chapter each for the pipes,
      wind system, drivetrain, case/base, and music subsystems, each
      citing the real tested generator tools
      (`tools/pipe_scale`/`wind_system`/`drivetrain`/`case_layout`/
      `program_reader`) and their actual formulas, flagging unverified
      physics (bent-pipe pitch correction, nozzle angle, flywheel-weight
      tradeoff, lip-material cut-up adjustment) exactly as honestly as
      the project's own design docs do — no formula invented or
      softened for the book; tuning and verification (the pressure-test
      jig, the mic-based tuner's own described procedure, the test-roll
      concept); builder success factors (the real research findings:
      voicing-before-full-case build order, bellows valve gasket
      material tradeoffs, household QC checks); an appendix on scales
      and note layouts (the standard Busker 20-note scale, the real
      68.1%/44.9% vs. 75.2%/49.9% note-optimization findings, offered
      only as an alternative, with the methodology's real limits stated);
      an appendix of further reading, organized by topic, pulling only
      from `docs/research/sources.md`'s real citations (no invented
      sources); and a 25-term manual index with chapter cross-references.
      Every chapter references at least one real figure id from
      `book/images/NEEDED-IMAGES.md` with standard Markdown image syntax.
      **Verified this session**: `python3 book/build.py --md-only` shows
      **0** `[MISSING CHAPTER]` blocks (all 15 non-front-matter chapters
      present, matching every id in `book/manifest.json`) and 16
      `[MISSING FIGURE]` placeholders rendering correctly (no real PNGs
      exist yet, exactly as expected — no broken paths); `python3
      book/build.py` (full PDF path, `pandoc`+`xelatex`) builds
      `book/build/barrelwright-book.pdf` successfully end to end, with
      only non-fatal missing-glyph warnings for a few Unicode math
      symbols (≈, ρ, ω, π, τ) in monospace code blocks, not a build
      failure. Every technical claim in the new chapters traces to an
      existing `docs/research/*.md` or `docs/design/*.md` file already
      cited in `docs/research/sources.md` — no new research was
      performed and no new source was invented for the book itself.

## Done (built, run, and verified this session)

- [x] **Full tune/roll preview player in the viewer** (`viewer/app.js` +
      `viewer/library.js`) — the item previously listed below under "Not
      started." Extends rather than replaces the melodic-preview feature
      bbd88cc added: each Library-tab catalog entry with a real `tune_file`
      now has a second button, "▶ Play full tune in 3D viewer," alongside
      the existing "▶ Preview melody." Clicking it switches to the 3D
      Viewer tab and plays the entire note sequence with real inter-note
      timing (`tempo_bpm`/`beats`, not just one pipe at a time on click),
      using each note's REAL per-pipe frequency from the currently loaded
      config's `pipes.json` (`app.js`'s new `getPipeFrequency`, reading
      `tools/pipe_scale`'s actual acoustics-derived `frequency_hz` — not a
      generic equal-tempered formula) when that MIDI note has a matching
      pipe, and visually highlights that pipe's real mesh (material
      color/emissive flash via the new `highlightPipe` export, reverted
      when the note ends) so the currently-sounding pipe is visible, not
      just audible. When a tune's note has **no** matching pipe in the
      loaded config (not every catalog tune fits the 20-note Busker scale
      — see the note-optimization findings above), it falls back to an
      equal-tempered frequency and says so plainly in the status line
      rather than silently mis-highlighting or skipping the note. A
      running status line (`app.js`'s `setStatusLine`, reusing the 3D
      view's existing `#status` element) shows `note i/N: <name> (real
      pipe, X Hz)` or the fallback wording live, and a final summary states
      how many of the tune's notes actually had a real pipe
      (`"every note matched"` vs. `"N of M notes had no matching pipe"`).
      Stop/restart is clean (clicking either button again, or a second
      entry's button, cancels the in-flight sequence's remaining timers
      and un-highlights the currently-lit pipe rather than stacking
      playback or leaving a pipe stuck highlighted). **Verified this
      session in a real browser** (local HTTP server, not `file://`):
      zero console errors across every test below; "Twinkle, Twinkle,
      Little Star" (all 42 notes fit the loaded 20-note-cardboard config)
      played end to end with the gold highlight visibly tracking from
      pipe to pipe in a screenshot, finishing with "every note matched a
      real pipe"; "The Entertainer" (789 notes, 11 of its MIDI notes fall
      outside this config's 20-note scale) correctly hit the fallback
      wording at notes 18 and 27 (`D#4`/`D#6`, no pipe, equal-tempered
      Hz shown) while every other note still used the real pipe frequency,
      and mid-playback Stop correctly cancelled the remaining ~750 notes
      with no stuck highlight and no console error; "London Bridge Is
      Falling Down" played and highlighted correctly too (second
      screenshot, different pipe lit); directly clicking a pipe in the 3D
      view afterward still worked correctly (`E4 (MIDI 64) — 329.628 Hz`,
      matching its real `pipes.json` entry), confirming this didn't
      regress the existing single-pipe click-to-play feature. **Verified
      2332b9d's two fixes still hold** before building on them this
      session: loaded `viewer/index.html` fresh with a console-error
      collector attached before any script ran — zero errors on load, zero
      after every interaction above; clicking individual pipes resolved to
      the correct pipe every time (no "random sounds"); pipe meshes
      rendered as the existing hollow-wall/mouth-opening geometry, not
      solid blocks, confirmed visually in every screenshot taken this
      session. **Honest scope limits, not hidden**: only catalog entries
      with a real `tune_file` get a playable button (8 of the 22 catalog
      entries' note sets are a full subset of the default 20-note-cardboard
      config's pipes — Twinkle Twinkle, Camptown Races, London Bridge, Mary
      Had a Little Lamb, Oh! Susanna, Pop Goes the Weasel, When the Saints
      Go Marching In, Yankee Doodle — and the other 7 transcribed entries
      play with some notes falling back to equal temperament, honestly
      flagged per-note rather than silently mis-pitched); the 7 catalog
      entries still flagged "not yet transcribed" (no `tune_file`) have no
      play button at all, same as before; this is still a **monophonic
      sine-tone preview**, not a simulation of the finished organ's real
      timbre/registers — same honesty caveat `viewer/LIBRARY.md` already
      states for the single-note preview, now also true of the full-tune
      player. `viewer/LIBRARY.md` updated to describe the new button.

## Active

- Nothing currently in progress between sessions — picking back up here next
  session with the items below.
- [ ] Not yet built: `config/examples/20-note-optimized-ragtime.json` (the
      alternative config the note-optimization analysis above
      recommends) — the analysis and recommendation are done, the actual
      example config file is not yet created.
- [ ] Not yet transcribed: Turkey in the Straw, Entrance of the
      Gladiators, Over the Waves, the Offenbach Can-Can, Old MacDonald
      Had a Farm, Row Row Row Your Boat, Skip to My Lou, Old Folks at
      Home — catalogued in `accompaniments/catalog.json` with verified
      PD basis but no note data yet (honestly flagged there rather than
      padded with guessed notes).

## Not started

- [ ] Website roll composer: pick public-domain songs (or upload a MIDI),
      see running length against the roll's physical budget, preview the
      whole arrangement in-browser (not just one pipe), then generate the
      punch file + matching spool/box plans — the natural successor to the
      existing single-pipe browser generator in `viewer/`, depends on the
      now-built `tools/program_reader` generator (done, see above) but the
      web UI itself is not yet built. **Partially addressed this session**:
      the in-browser full-tune preview half of this (play the whole
      arrangement with real timing/pitch/visual highlight) is now built,
      see "Full tune/roll preview player" above — still not built: picking
      a song to generate an actual punch file/roll length budget/spool-box
      plan from inside the viewer (that part still only exists as the
      separate `tools/program_reader` CLI).
- [ ] STL export for 3D-printed pipe/stopper parts (SVG only so far).
- [ ] Centrifugal/flyball speed-governor part (documented upgrade path in
      `docs/design/10-drivetrain-generator.md`/US Patent 648,193, not
      designed or built) and a connecting-rod-length/hose-barb generator
      (needs bellows-stroke geometry from the wind-system stage wired in
      as an input).
- [ ] Name confirmation with Lewis ("Barrelwright" is a working codename,
      collision-checked but not signed off).
- [ ] A physical prototype of even one pipe, to validate the voicing margin
      and cut-up formula against a real build, not just the physics.
- [ ] `tools/pipe_scale` bend support: per-note bend angle/position config,
      the acoustic-shortening correction, and generated miter-joint panel
      geometry — design written up in `docs/design/07-bent-pipes-compact-
      footprint.md`, not yet built. The bend-shortening formula in that doc
      is an explicitly labeled approximation (linear angle-scaling of a
      figure measured for round tubing, applied to our square pipes) —
      treat the first bent pipe actually built as a validation test of that
      formula, not as confirmation it's already correct.
- [ ] Pipe-rack and case-layout per-note footprint generation for bent
      notes (straight-pipe rack only exists today).

## Deferred future sub-projects (not required for a working base kit)

- [ ] Semi-automated hole-punch add-on device (stepper feed + solenoid
      punch) for full-length rolls/booklets — effectively a small CNC
      machine in its own right; see `docs/design/05-program-readers-and-
      roll-options.md`.
- [ ] Percussion, conductor figure, stop-pull rank selector — see
      `docs/design/00-overview-and-goals.md`'s non-goals section.

## Known open questions worth flagging before going further

- The stopped→open transition at `stop_below_midi` currently produces a
  visible sounding-length jump (stopped pipes run roughly half the length of
  an open pipe at the same pitch) — see
  `generated/pipes/20-note-cardboard/cutlist.csv`, notes 62→64. This is
  acoustically correct but means the case's pipe bay has a step in required
  height right at that boundary. Worth deciding whether to smooth the
  transition (e.g. a short run of "half-stopped"/chimney pipes) or just
  design the case bay around the step — not yet decided.
