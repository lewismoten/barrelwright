"""Tests for case_layout/layout.py — run with: python3 tests/test_layout.py
or python3 -m pytest tests/."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from case_layout.layout import (
    effective_pipe_height_mm, compute_bay_regions, compute_pipe_bay,
    compute_case_footprint, needs_center_brace, verify_square,
    verify_pipe_bay_fits_all, PressureBoxBay, PIPE_CLEARANCE_MM,
    WALL_CLEARANCE_MM, HEADROOM_MM, BRACE_SPAN_RATIO_LIMIT,
)


def _pipe(note_name, width_mm, depth_mm, total_length_mm, stopped, **extra):
    d = {
        "note_name": note_name, "width_mm": width_mm, "depth_mm": depth_mm,
        "total_length_mm": total_length_mm, "stopped": stopped,
    }
    d.update(extra)
    return d


def _pipes_json(pipes):
    return {"organ_name": "test", "wind": {}, "pipe_count": len(pipes), "pipes": pipes, "warnings": []}


# --- effective_pipe_height_mm (bend support) --------------------------------

def test_straight_pipe_height_is_total_length():
    p = _pipe("C4", 50, 50, 400, True)
    assert effective_pipe_height_mm(p) == 400


def test_90_degree_bend_drops_height_to_just_the_straight_run():
    # Bend at 200mm from the foot, 90 degrees -> remaining 200mm runs
    # horizontal, contributing ~0 extra vertical height.
    p = _pipe("A3", 70, 70, 455, True, bend_angle_deg=90, bend_position_mm=200)
    h = effective_pipe_height_mm(p)
    assert abs(h - 200) < 1e-6


def test_45_degree_bend_reduces_height_less_than_90_degree():
    base = dict(note_name="A3", width_mm=70, depth_mm=70, total_length_mm=455, stopped=True,
                bend_position_mm=200)
    h45 = effective_pipe_height_mm({**base, "bend_angle_deg": 45})
    h90 = effective_pipe_height_mm({**base, "bend_angle_deg": 90})
    h0 = effective_pipe_height_mm({**base, "bend_angle_deg": 0})
    assert h0 == 455
    assert h90 < h45 < h0


def test_bend_position_past_total_length_is_ignored():
    p = _pipe("A3", 70, 70, 455, True, bend_angle_deg=90, bend_position_mm=9999)
    assert effective_pipe_height_mm(p) == 455


# --- compute_bay_regions: stopped/open stepped bay --------------------------

def test_bay_groups_contiguous_stopped_and_open_runs():
    pipes = [
        _pipe("A3", 70, 70, 455, True),
        _pipe("B3", 61, 61, 410, True),
        _pipe("C4", 57, 57, 390, True),
        _pipe("E4", 43, 43, 570, False),  # stopped->open jump: longer, not shorter
        _pipe("F4", 40, 40, 539, False),
    ]
    regions = compute_bay_regions(pipes)
    assert len(regions) == 2
    assert regions[0].stopped is True
    assert regions[1].stopped is False
    # the open region must be taller (reflects the real acoustic jump)
    assert regions[1].height_mm > regions[0].height_mm


def test_bay_region_height_step_matches_known_open_question():
    # docs/progress.md's "Known open questions": stopped pipes run roughly
    # half the length of an open pipe at the same pitch, producing a visible
    # step. Confirm our stepped-bay model actually produces a step > 0
    # rather than silently flattening it to one height.
    pipes = [
        _pipe("B3", 61, 61, 410, True),
        _pipe("E4", 43, 43, 570, False),
    ]
    bay = compute_pipe_bay(pipes)
    assert bay.height_step_mm > 0
    assert len(bay.regions) == 2


def test_all_stopped_or_all_open_gives_one_region_no_step():
    pipes = [_pipe("C4", 57, 57, 390, True), _pipe("D4", 50, 50, 352, True)]
    bay = compute_pipe_bay(pipes)
    assert len(bay.regions) == 1
    assert bay.height_step_mm == 0


# --- compute_pipe_bay width/depth scale with pipe count/size ----------------

def test_more_pipes_grows_bay_width():
    small = [_pipe("C4", 57, 57, 390, True)]
    big = small + [_pipe("D4", 50, 50, 352, True), _pipe("E4", 43, 43, 300, True)]
    bay_small = compute_pipe_bay(small)
    bay_big = compute_pipe_bay(big)
    assert bay_big.total_width_mm > bay_small.total_width_mm


def test_wider_pipes_grow_bay_width_and_depth():
    narrow = [_pipe("C6", 10, 10, 160, False)]
    wide = [_pipe("A3", 70, 70, 455, True)]
    bay_narrow = compute_pipe_bay(narrow)
    bay_wide = compute_pipe_bay(wide)
    assert bay_wide.total_width_mm > bay_narrow.total_width_mm
    assert bay_wide.max_depth_mm > bay_narrow.max_depth_mm


def test_bigger_pipe_count_correctly_grows_the_case():
    small_json = _pipes_json([_pipe("C4", 57, 57, 390, True)])
    big_json = _pipes_json([
        _pipe("A3", 70, 70, 455, True), _pipe("B3", 61, 61, 410, True),
        _pipe("C4", 57, 57, 390, True), _pipe("D4", 50, 50, 352, True),
        _pipe("E4", 43, 43, 570, False), _pipe("F4", 40, 40, 539, False),
    ])
    case_small = compute_case_footprint(small_json, tier="hardware")
    case_big = compute_case_footprint(big_json, tier="hardware")
    assert case_big.case_width_mm > case_small.case_width_mm


def test_bent_pipe_config_reduces_required_case_height():
    straight_json = _pipes_json([_pipe("A3", 70, 70, 455, True)])
    bent_json = _pipes_json([
        _pipe("A3", 70, 70, 455, True, bend_angle_deg=90, bend_position_mm=150)
    ])
    case_straight = compute_case_footprint(straight_json, tier="hardware")
    case_bent = compute_case_footprint(bent_json, tier="hardware")
    assert case_bent.case_height_mm < case_straight.case_height_mm
    assert case_bent.bay.max_height_mm < case_straight.bay.max_height_mm


# --- panel/brace sizing ------------------------------------------------------

def test_needs_center_brace_flags_long_thin_span():
    needs, reason = needs_center_brace(2000, 4.0)  # 500:1, way over the limit
    assert needs is True
    assert "brace" in reason


def test_needs_center_brace_false_for_short_span():
    needs, reason = needs_center_brace(100, 12.0)  # ~8:1
    assert needs is False


def test_brace_ratio_limit_is_a_module_constant_not_magic_number():
    # sanity: the limit used by needs_center_brace matches the documented
    # constant, so docs/design/11-...md's cited number can't silently drift
    # out of sync with the code.
    needs_at_limit, _ = needs_center_brace(BRACE_SPAN_RATIO_LIMIT * 10, 10.0)
    assert needs_at_limit is False
    needs_over, _ = needs_center_brace(BRACE_SPAN_RATIO_LIMIT * 10 + 1, 10.0)
    assert needs_over is True


def test_case_footprint_panel_count_and_names():
    pipes_json = _pipes_json([_pipe("C4", 57, 57, 390, True), _pipe("E4", 43, 43, 570, False)])
    case = compute_case_footprint(pipes_json, tier="makerspace")
    names = {p.name for p in case.panels}
    assert names == {"base", "side_left", "side_right", "front", "back", "pressure_box_lid"}
    assert case.motor_mount is None


def test_motor_mount_is_optional_and_additive():
    pipes_json = _pipes_json([_pipe("C4", 57, 57, 390, True)])
    without = compute_case_footprint(pipes_json, include_motor_mount=False)
    with_mount = compute_case_footprint(pipes_json, include_motor_mount=True)
    assert without.motor_mount is None
    assert with_mount.motor_mount is not None
    assert "OPTIONAL" in with_mount.motor_mount.name
    # motor mount must not change the required case dimensions (additive,
    # not required — docs/design/00-overview-and-goals.md non-goals framing)
    assert without.case_width_mm == with_mount.case_width_mm
    assert without.case_height_mm == with_mount.case_height_mm


def test_tier_changes_panel_thickness():
    pipes_json = _pipes_json([_pipe("C4", 57, 57, 390, True)])
    trash = compute_case_footprint(pipes_json, tier="trash")
    hardware = compute_case_footprint(pipes_json, tier="hardware")
    makerspace = compute_case_footprint(pipes_json, tier="makerspace")
    assert trash.panels[0].thickness_mm != hardware.panels[0].thickness_mm
    assert makerspace.panels[0].thickness_mm != hardware.panels[0].thickness_mm


# --- dry-fit checks (docs/design/02-build-stages.md stage 13's test) -------

def test_verify_square_passes_equal_diagonals():
    ok, _ = verify_square(1000.0, 1000.3, tolerance_mm=2.0)
    assert ok is True


def test_verify_square_fails_unequal_diagonals():
    ok, reason = verify_square(1000.0, 1010.0, tolerance_mm=2.0)
    assert ok is False
    assert "10.00mm" in reason


def test_verify_pipe_bay_fits_all_passes_for_generated_pipes():
    pipes = [_pipe("C4", 57, 57, 390, True), _pipe("E4", 43, 43, 570, False)]
    bay = compute_pipe_bay(pipes)
    failures = verify_pipe_bay_fits_all(pipes, bay)
    assert failures == []


def test_verify_pipe_bay_fits_all_catches_an_oversized_pipe():
    pipes = [_pipe("C4", 57, 57, 390, True)]
    bay = compute_pipe_bay(pipes)
    # simulate a config change that grew one pipe after the bay was already
    # computed from the old list — the dry-fit check must catch this before
    # glue-up, per the stage-13 test requirement.
    grown = [_pipe("C4", 57, 57, 999, True)]
    failures = verify_pipe_bay_fits_all(grown, bay)
    assert len(failures) == 1
    assert "C4" in failures[0]


def test_verify_pipe_bay_fits_all_catches_unassigned_pipe():
    pipes = [_pipe("C4", 57, 57, 390, True)]
    bay = compute_pipe_bay(pipes)
    extra = pipes + [_pipe("G4", 35, 35, 300, False)]
    failures = verify_pipe_bay_fits_all(extra, bay)
    assert any("not assigned" in f for f in failures)


def _run_all():
    import sys as _sys
    mod = _sys.modules[__name__]
    tests = [getattr(mod, n) for n in dir(mod) if n.startswith("test_")]
    passed, failed = 0, 0
    for t in tests:
        try:
            t()
            passed += 1
        except AssertionError as e:
            failed += 1
            print(f"FAIL {t.__name__}: {e}")
        except Exception as e:
            failed += 1
            print(f"ERROR {t.__name__}: {e!r}")
    print(f"{passed}/{passed + failed} passed")
    return failed == 0


if __name__ == "__main__":
    raise SystemExit(0 if _run_all() else 1)
