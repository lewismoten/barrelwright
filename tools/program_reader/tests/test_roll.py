"""Tests for roll.py — run with: python3 tools/program_reader/tests/test_roll.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from program_reader.roll import (
    RollConfig, JOHN_SMITH_BUSKER_COMPATIBLE_PRESET,
    track_positions, check_track_spacing, default_chords,
    build_test_program, build_tune_program,
    holes_overlap, check_no_hole_overlaps,
    program_duration_seconds, hole_pattern_svg, punch_guide_svg,
)

NOTES_20 = [57, 59, 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84, 86, 88, 89]


def test_preset_matches_documented_140mm_4mm_default():
    assert JOHN_SMITH_BUSKER_COMPATIBLE_PRESET.roll_width_mm == 140.0
    assert JOHN_SMITH_BUSKER_COMPATIBLE_PRESET.hole_diameter_mm == 4.0
    # and it's only ever a *default* — the field is freely overridable
    custom = RollConfig(roll_width_mm=200.0, hole_diameter_mm=3.0)
    assert custom.roll_width_mm == 200.0


def test_track_positions_span_usable_width_within_margins():
    cfg = RollConfig(roll_width_mm=140.0, margin_mm=10.0)
    positions = track_positions(NOTES_20, cfg)
    xs = sorted(positions.values())
    assert xs[0] == cfg.margin_mm
    assert abs(xs[-1] - (cfg.roll_width_mm - cfg.margin_mm)) < 1e-9
    for x in xs:
        assert cfg.margin_mm - 1e-9 <= x <= cfg.roll_width_mm - cfg.margin_mm + 1e-9


def test_track_positions_map_note_to_correct_position_by_pitch_order():
    cfg = RollConfig(roll_width_mm=140.0, margin_mm=10.0)
    positions = track_positions(NOTES_20, cfg)
    ordered = sorted(NOTES_20)
    # lowest note gets the first track, highest note gets the last track
    assert positions[ordered[0]] < positions[ordered[1]] < positions[ordered[-1]]
    # evenly spaced
    xs = [positions[n] for n in ordered]
    step = xs[1] - xs[0]
    for a, b in zip(xs, xs[1:]):
        assert abs((b - a) - step) < 1e-6


def test_check_track_spacing_flags_too_narrow_roll():
    # 20 tracks squeezed into a roll far too narrow for 4mm holes
    cfg = RollConfig(roll_width_mm=30.0, hole_diameter_mm=4.0, margin_mm=2.0)
    warnings = check_track_spacing(NOTES_20, cfg)
    assert warnings, "expected a warning for an over-narrow roll"


def test_check_track_spacing_clean_for_documented_preset():
    warnings = check_track_spacing(NOTES_20, JOHN_SMITH_BUSKER_COMPATIBLE_PRESET)
    assert warnings == []


def test_default_chords_generic_for_any_note_list():
    chords = default_chords(NOTES_20)
    assert len(chords) >= 2
    for chord in chords:
        assert all(n in NOTES_20 for n in chord)
        assert len(chord) >= 2


def test_build_test_program_includes_every_note_once_in_order():
    cfg = JOHN_SMITH_BUSKER_COMPATIBLE_PRESET
    program = build_test_program(NOTES_20, cfg)
    single_note_events = [e for e in program.events if len(e.notes) == 1]
    assert [e.notes[0] for e in single_note_events] == sorted(NOTES_20)


def test_build_test_program_includes_chords():
    cfg = JOHN_SMITH_BUSKER_COMPATIBLE_PRESET
    program = build_test_program(NOTES_20, cfg)
    multi_note_events = [e for e in program.events if len(e.notes) > 1]
    assert len(multi_note_events) >= 2


def test_build_test_program_events_strictly_increase_in_position():
    cfg = JOHN_SMITH_BUSKER_COMPATIBLE_PRESET
    program = build_test_program(NOTES_20, cfg)
    positions = [e.position_mm for e in program.events]
    assert positions == sorted(positions)
    assert len(set(positions)) == len(positions)  # no two events share a position


def test_holes_do_not_overlap_for_documented_preset():
    cfg = JOHN_SMITH_BUSKER_COMPATIBLE_PRESET
    program = build_test_program(NOTES_20, cfg)
    assert check_no_hole_overlaps(program) == []


def test_holes_overlap_detects_coincident_holes():
    cfg = RollConfig()
    program = build_test_program([60, 62], cfg)
    a, b = program.holes[0], program.holes[0]
    assert holes_overlap(a, b) is False  # identical object, not "two" holes
    from program_reader.roll import Hole
    close = Hole(note=99, track_index=0, x_mm=a.x_mm + 0.1, y_mm=a.y_mm, diameter_mm=a.diameter_mm)
    assert holes_overlap(a, close) is True
    far = Hole(note=99, track_index=0, x_mm=a.x_mm + 50, y_mm=a.y_mm, diameter_mm=a.diameter_mm)
    assert holes_overlap(a, far) is False


def test_build_tune_program_rejects_notes_outside_configured_scale():
    cfg = JOHN_SMITH_BUSKER_COMPATIBLE_PRESET
    try:
        build_tune_program(NOTES_20, [{"midi": 61, "beats": 1}], cfg)  # C#4, not in NOTES_20
        assert False, "expected ValueError for an out-of-scale note"
    except ValueError as e:
        assert "not in the instrument" in str(e)


def test_build_tune_program_positions_follow_cumulative_beats():
    cfg = RollConfig(mm_per_beat=20.0, lead_in_mm=40.0)
    tune_notes = [{"midi": 60, "beats": 1}, {"midi": 62, "beats": 2}, {"midi": 64, "beats": 1}]
    program = build_tune_program(NOTES_20, tune_notes, cfg)
    assert program.events[0].position_mm == 40.0
    assert program.events[1].position_mm == 40.0 + 1 * 20.0
    assert program.events[2].position_mm == 40.0 + 3 * 20.0
    assert check_no_hole_overlaps(program) == []


def test_program_duration_seconds():
    cfg = RollConfig()
    tune_notes = [{"midi": 60, "beats": 1}] * 4  # 4 beats total
    program = build_tune_program(NOTES_20, tune_notes, cfg)
    assert abs(program_duration_seconds(program, tempo_bpm=60) - 4.0) < 1e-9


def test_hole_pattern_svg_contains_roll_outline_and_every_hole():
    cfg = JOHN_SMITH_BUSKER_COMPATIBLE_PRESET
    program = build_test_program(NOTES_20, cfg, title="Test roll")
    svg = hole_pattern_svg(program)
    assert svg.count("<circle") == len(program.holes)
    assert "Test roll" in svg
    assert f"{cfg.roll_width_mm}mm roll" in svg


def test_punch_guide_svg_has_crosshairs_and_ruler_ticks():
    cfg = JOHN_SMITH_BUSKER_COMPATIBLE_PRESET
    program = build_test_program(NOTES_20, cfg, title="Test roll")
    svg = punch_guide_svg(program)
    # two lines per hole (crosshair) plus ruler ticks
    assert svg.count("<line") >= len(program.holes) * 2
    assert "manual punch guide" in svg


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS {t.__name__}")
        except AssertionError as e:
            failed += 1
            print(f"FAIL {t.__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    raise SystemExit(1 if failed else 0)
