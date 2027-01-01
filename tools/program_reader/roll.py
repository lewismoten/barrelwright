"""
roll.py — test-roll/booklet generator and manual hole-punch template.

Generates a standardized test-roll/booklet hole pattern from the same
`notes` config tools/pipe_scale consumes (one more consumer of the single
source of truth — see docs/design/05-program-readers-and-roll-options.md,
"A standardized test roll/booklet"): every configured note once, in pitch
order, plus a few simple chords exercising the multi-note pressure check
from docs/design/04-tuning-and-verification.md.

Also builds a roll program from a real tune (see tunes/), for the punch
file behind an actual example song.

Roll geometry defaults to the 140mm-wide / 4mm-hole preset documented in a
freely-posted technical note for the John Smith Busker organ's own 20-note
format (Wallace Venable's "Smith-20.gam" gamma file comment: "Layout uses a
140 mm wide roll with 4 mm holes") — not anything copied from the paid
plans themselves, same sourcing line already drawn in
docs/research/sources.md. Every dimension below is a `RollConfig` field,
not a hardcoded constant: a builder with a different note count, hole
size, or roll width changes the config, not this file. This module does
NOT reproduce John Smith's/Raffin's actual tracker-bar hole-position table
(that is specific, proprietary plan geometry) — track positions here are
computed fresh, evenly spaced across the configured roll width.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # allow `from pipe_scale import ...`

from pipe_scale.scale import midi_to_name
# Reuse the existing engrave/stroke-and-font conventions instead of
# reinventing them (docs/design/08-engraving-joints-and-voicing-
# registration.md) — these are "private" (leading underscore) in
# svg_export.py only because they're call-site helpers, not because reuse
# elsewhere is discouraged.
from pipe_scale.svg_export import _svg_header, _text, _line, _rect


@dataclass
class RollConfig:
    """Every field here is a config option — see module docstring for why
    140mm/4mm is only ever the *default*, never hardcoded elsewhere."""
    roll_width_mm: float = 140.0
    hole_diameter_mm: float = 4.0
    margin_mm: float = 10.0        # edge margin, each side, before the first/last track
    min_track_gap_mm: float = 1.5  # min clearance between adjacent hole EDGES (not centers)
    note_step_mm: float = 14.0     # along-roll distance per test-roll step
    chord_gap_mm: float = 10.0     # extra gap before the chord section
    lead_in_mm: float = 40.0       # blank leader before the first hole (feed/grip margin)
    lead_out_mm: float = 40.0      # blank trailer after the last hole
    mm_per_beat: float = 20.0      # tune mode only: roll length per musical beat (the "duration budget")

    @classmethod
    def from_dict(cls, d: dict) -> "RollConfig":
        known = {f: d[f] for f in cls.__dataclass_fields__ if f in d}
        return cls(**known)


# A named preset, not a value baked into the dataclass defaults themselves
# — kept here so it's obviously optional, documented, and swappable, per
# the task's "keep it a config option, not hardcoded" requirement.
JOHN_SMITH_BUSKER_COMPATIBLE_PRESET = RollConfig(roll_width_mm=140.0, hole_diameter_mm=4.0)


@dataclass
class Hole:
    note: int
    track_index: int
    x_mm: float   # lateral position across the roll width
    y_mm: float   # position along the roll length (direction of travel)
    diameter_mm: float


@dataclass
class RollEvent:
    position_mm: float
    notes: list[int]
    label: str
    beats: float = 1.0


@dataclass
class RollProgram:
    notes: list[int]            # the full instrument note list, sorted ascending (defines the tracks)
    events: list[RollEvent]
    holes: list[Hole]
    roll_length_mm: float
    roll_width_mm: float
    title: str = "Program"


def track_positions(notes: list[int], cfg: RollConfig) -> dict[int, float]:
    """Lateral (x) position for each note's track, evenly spaced across the
    usable roll width (roll_width_mm - 2*margin_mm). The instrument's full
    note list defines the tracks — a tune only ever uses a subset of them,
    but the tracker bar itself is built once for the whole scale."""
    ordered = sorted(notes)
    usable = cfg.roll_width_mm - 2 * cfg.margin_mm
    if usable <= 0:
        raise ValueError(f"roll_width_mm ({cfg.roll_width_mm}) too small for margin_mm ({cfg.margin_mm}) x2")
    if len(ordered) == 1:
        return {ordered[0]: cfg.roll_width_mm / 2}
    spacing = usable / (len(ordered) - 1)
    return {note: cfg.margin_mm + i * spacing for i, note in enumerate(ordered)}


def check_track_spacing(notes: list[int], cfg: RollConfig) -> list[str]:
    """Warn if adjacent tracks would be closer than hole_diameter +
    min_track_gap (punched holes could tear into each other)."""
    positions = track_positions(notes, cfg)
    ordered = sorted(notes)
    warnings: list[str] = []
    min_spacing = cfg.hole_diameter_mm + cfg.min_track_gap_mm
    for a, b in zip(ordered, ordered[1:]):
        gap = positions[b] - positions[a]
        if gap < min_spacing:
            warnings.append(
                f"tracks for {midi_to_name(a)} and {midi_to_name(b)} are only "
                f"{gap:.2f}mm apart (need >= {min_spacing:.2f}mm for "
                f"{cfg.hole_diameter_mm}mm holes) — widen roll_width_mm, "
                f"reduce margin_mm, or reduce the note count"
            )
    return warnings


def default_chords(notes: list[int]) -> list[list[int]]:
    """A couple of simple 2/3-note chords picked generically from whatever
    note list is configured (no assumption of a diatonic/chromatic
    structure), to exercise the multi-note pressure check in
    docs/design/04-tuning-and-verification.md. Picks evenly-spaced indices
    from the sorted note list so this works for any scale."""
    ordered = sorted(notes)
    n = len(ordered)
    chords: list[list[int]] = []
    if n >= 2:
        chords.append([ordered[0], ordered[n // 2]])
    if n >= 3:
        chords.append([ordered[0], ordered[n // 2], ordered[-1]])
    if n >= 4:
        chords.append([ordered[n // 4], ordered[n // 2], ordered[(3 * n) // 4]])
    return chords


def _holes_for_event(event: RollEvent, positions: dict[int, float], ordered: list[int], hole_diameter_mm: float) -> list[Hole]:
    return [
        Hole(note=n, track_index=ordered.index(n), x_mm=positions[n], y_mm=event.position_mm, diameter_mm=hole_diameter_mm)
        for n in event.notes
    ]


def build_test_program(notes: list[int], cfg: RollConfig, title: str = "Test roll/booklet") -> RollProgram:
    """Every configured note once, in pitch order, then a few chords."""
    ordered = sorted(notes)
    positions = track_positions(ordered, cfg)

    events: list[RollEvent] = []
    y = cfg.lead_in_mm
    for note in ordered:
        events.append(RollEvent(position_mm=y, notes=[note], label=midi_to_name(note)))
        y += cfg.note_step_mm

    y += cfg.chord_gap_mm
    for chord in default_chords(ordered):
        label = "+".join(midi_to_name(n) for n in chord)
        events.append(RollEvent(position_mm=y, notes=chord, label=label))
        y += cfg.note_step_mm

    roll_length = y + cfg.lead_out_mm

    holes: list[Hole] = []
    for event in events:
        holes.extend(_holes_for_event(event, positions, ordered, cfg.hole_diameter_mm))

    return RollProgram(notes=ordered, events=events, holes=holes,
                        roll_length_mm=roll_length, roll_width_mm=cfg.roll_width_mm, title=title)


def build_tune_program(full_notes: list[int], tune_notes: list[dict], cfg: RollConfig, title: str = "Tune") -> RollProgram:
    """Build a roll program for a real tune. `tune_notes` is a list of
    {"midi": int, "beats": float} (see tunes/*.json) — simultaneous notes
    (a chord) share the same cumulative beat offset, so pass them as
    separate entries with the same running position. Roll length per beat
    is cfg.mm_per_beat — the duration-budget link between musical time and
    physical roll length described in docs/design/05-...md."""
    ordered = sorted(full_notes)
    positions = track_positions(ordered, cfg)

    missing = sorted({n["midi"] for n in tune_notes} - set(ordered))
    if missing:
        raise ValueError(
            f"tune uses note(s) not in the instrument's configured note list: "
            f"{[midi_to_name(m) for m in missing]}"
        )

    events: list[RollEvent] = []
    cumulative_beats = 0.0
    for n in tune_notes:
        y = cfg.lead_in_mm + cumulative_beats * cfg.mm_per_beat
        events.append(RollEvent(position_mm=y, notes=[n["midi"]], label=midi_to_name(n["midi"]), beats=n["beats"]))
        cumulative_beats += n["beats"]

    roll_length = cfg.lead_in_mm + cumulative_beats * cfg.mm_per_beat + cfg.lead_out_mm

    holes: list[Hole] = []
    for event in events:
        holes.extend(_holes_for_event(event, positions, ordered, cfg.hole_diameter_mm))

    return RollProgram(notes=ordered, events=events, holes=holes,
                        roll_length_mm=roll_length, roll_width_mm=cfg.roll_width_mm, title=title)


def holes_overlap(a: Hole, b: Hole) -> bool:
    """True if two holes' punched circles would physically overlap."""
    if a is b:
        return False
    dx = a.x_mm - b.x_mm
    dy = a.y_mm - b.y_mm
    dist = math.hypot(dx, dy)
    return dist < (a.diameter_mm / 2 + b.diameter_mm / 2)


def check_no_hole_overlaps(program: RollProgram) -> list[str]:
    warnings: list[str] = []
    holes = program.holes
    for i, a in enumerate(holes):
        for b in holes[i + 1:]:
            if holes_overlap(a, b):
                warnings.append(
                    f"holes for {midi_to_name(a.note)}@y={a.y_mm:.1f} and "
                    f"{midi_to_name(b.note)}@y={b.y_mm:.1f} overlap"
                )
    return warnings


def program_duration_seconds(program: RollProgram, tempo_bpm: float) -> float:
    total_beats = sum(e.beats for e in program.events)
    return (total_beats / tempo_bpm) * 60.0 if tempo_bpm > 0 else 0.0


# --- SVG export --------------------------------------------------------
# Cut/engrave color convention matches docs/design/08-...md and
# tools/pipe_scale/svg_export.py exactly: black = roll outline/cut, red =
# punched hole, gray = reference tick, dark green = engraved label text.

def _circle(cx: float, cy: float, r: float, stroke: str = "red", stroke_width: float = 0.15, fill: str = "none") -> str:
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>\n'


def hole_pattern_svg(program: RollProgram) -> str:
    """The cuttable/punchable hole-pattern SVG: the roll outline plus one
    red circle per hole, sized to hole_diameter_mm, at its real (x, y)
    position."""
    label_margin = 15.0
    side_margin = 30.0  # room for per-row note labels to the right of the roll
    width = program.roll_width_mm + side_margin
    height = program.roll_length_mm + label_margin * 2

    svg = [_svg_header(width, height)]
    svg.append(_rect(0, label_margin, program.roll_width_mm, program.roll_length_mm, stroke="black"))
    diam = program.holes[0].diameter_mm if program.holes else 0.0
    svg.append(_text(2, 8, f"{program.title} — {program.roll_width_mm}mm roll, {diam}mm holes", size=3.0))

    for event in program.events:
        y = event.position_mm + label_margin
        svg.append(_line(0, y, 4, y, stroke="gray", stroke_width=0.1))
        svg.append(_text(program.roll_width_mm + 2, y + 1, event.label, size=2.2, stroke="darkgreen"))

    for hole in program.holes:
        cy = hole.y_mm + label_margin
        svg.append(_circle(hole.x_mm, cy, hole.diameter_mm / 2))

    svg.append("</svg>\n")
    return "".join(svg)


def punch_guide_svg(program: RollProgram) -> str:
    """The manual hole-punch template/guide (trash/hardware tier, per
    docs/design/05-...md "Hole-cutting tooling"): printed crosshairs at
    each hole's exact center plus a measured ruler down the left edge, so a
    builder lines a standard paper punch up by eye against a printed sheet
    — this IS the tool, not a physical jig to build."""
    label_margin = 15.0
    side_margin = 30.0
    width = program.roll_width_mm + side_margin
    height = program.roll_length_mm + label_margin * 2

    svg = [_svg_header(width, height)]
    svg.append(_rect(0, label_margin, program.roll_width_mm, program.roll_length_mm, stroke="black"))
    svg.append(_text(2, 8, f"{program.title} — manual punch guide ({program.roll_width_mm}mm roll)", size=3.0))
    svg.append(_text(2, 12, "Align roll's left edge to 0 on this ruler; punch at each crosshair.", size=2.0))

    # ruler ticks every 10mm down the left edge
    y = 0.0
    while y <= program.roll_length_mm:
        ty = y + label_margin
        svg.append(_line(-3, ty, 0, ty, stroke="black", stroke_width=0.1))
        svg.append(_text(-14, ty + 1, f"{y:.0f}", size=1.8))
        y += 10.0

    cross = max(1.5, program.holes[0].diameter_mm / 2 if program.holes else 2.0)
    for hole in program.holes:
        cy = hole.y_mm + label_margin
        svg.append(_line(hole.x_mm - cross, cy, hole.x_mm + cross, cy, stroke="red", stroke_width=0.1))
        svg.append(_line(hole.x_mm, cy - cross, hole.x_mm, cy + cross, stroke="red", stroke_width=0.1))
        svg.append(_text(hole.x_mm + cross + 1, cy + 1,
                          f"{midi_to_name(hole.note)} x={hole.x_mm:.1f} y={hole.y_mm:.1f}", size=1.6))

    svg.append("</svg>\n")
    return "".join(svg)
