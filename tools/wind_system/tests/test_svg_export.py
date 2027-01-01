"""Tests for wind_system/svg_export.py.

Run with: python3 tools/wind_system/tests/test_svg_export.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from pipe_scale.scale import ScaleConfig, compute_rank
from wind_system.sizing import compute_wind_sizing
from wind_system.svg_export import (
    bellows_layout, bellows_svg, reservoir_layout, reservoir_svg,
    pressure_box_layout, pressure_box_svg, MATERIAL_THICKNESS_MM, _validate_tier,
)

EXAMPLES = Path(__file__).resolve().parent.parent.parent.parent / "config" / "examples"


def _report():
    cfg = json.loads((EXAMPLES / "20-note-cardboard.json").read_text())
    return compute_wind_sizing(cfg), cfg


def test_validate_tier_rejects_unknown():
    try:
        _validate_tier("gold-plated")
        assert False, "should have raised"
    except ValueError:
        pass


def test_bellows_layout_bigger_displacement_gives_bigger_board():
    report, _ = _report()
    small_layout = bellows_layout(report.bellows, material_tier="trash")
    # Artificially scale up displacement to confirm board area grows with it
    import dataclasses
    bigger_bellows = dataclasses.replace(report.bellows, displacement_per_stroke_m3=report.bellows.displacement_per_stroke_m3 * 3)
    big_layout = bellows_layout(bigger_bellows, material_tier="trash")
    assert big_layout.board_width_mm > small_layout.board_width_mm


def test_bellows_svg_contains_expected_parts_and_is_outline_only():
    report, _ = _report()
    layout = bellows_layout(report.bellows, material_tier="trash")
    svg = bellows_svg(layout)
    assert "Top board" in svg
    assert "Bottom board" in svg
    assert "Gusset" in svg
    assert "inlet valve" in svg
    assert 'fill="none"' in svg


def test_bellows_svg_all_three_material_tiers_render():
    report, _ = _report()
    for tier in ("trash", "hardware", "makerspace"):
        layout = bellows_layout(report.bellows, material_tier=tier)
        svg = bellows_svg(layout)
        assert tier in svg
        assert layout.material_thickness_mm == MATERIAL_THICKNESS_MM[tier]


def test_reservoir_layout_scales_with_buffer_volume():
    report, _ = _report()
    import dataclasses
    small = reservoir_layout(report.reservoir, material_tier="trash")
    bigger_res = dataclasses.replace(report.reservoir, buffer_volume_m3=report.reservoir.buffer_volume_m3 * 4)
    big = reservoir_layout(bigger_res, material_tier="trash")
    assert big.length_mm * big.width_mm > small.length_mm * small.width_mm


def test_reservoir_svg_has_relief_valve_and_weight():
    report, _ = _report()
    layout = reservoir_layout(report.reservoir, material_tier="hardware", pressure_mm_wc=report.pressure_mm_wc)
    svg = reservoir_svg(layout)
    assert "relief/spill valve" in svg
    assert "weighted-top trim load" in svg
    assert layout.weight_kg > 0


def test_pressure_box_sized_from_actual_pipe_count():
    cfg = json.loads((EXAMPLES / "20-note-cardboard.json").read_text())
    scale_cfg = ScaleConfig.from_dict(cfg["scale"])
    rank_20 = compute_rank(cfg["notes"], scale_cfg)
    rank_5 = compute_rank(cfg["notes"][:5], scale_cfg)
    layout_20 = pressure_box_layout(rank_20, material_tier="trash")
    layout_5 = pressure_box_layout(rank_5, material_tier="trash")
    assert len(layout_20.feed_holes) == 20
    assert len(layout_5.feed_holes) == 5
    assert layout_20.length_mm > layout_5.length_mm


def test_pressure_box_svg_has_one_hole_label_per_pipe():
    cfg = json.loads((EXAMPLES / "20-note-cardboard.json").read_text())
    scale_cfg = ScaleConfig.from_dict(cfg["scale"])
    rank = compute_rank(cfg["notes"], scale_cfg)
    layout = pressure_box_layout(rank, material_tier="makerspace")
    svg = pressure_box_svg(layout)
    for p in rank:
        assert p.note_name in svg
    assert "inspection window" in svg


if __name__ == "__main__":
    failures = 0
    tests = [(name, fn) for name, fn in list(globals().items()) if name.startswith("test_") and callable(fn)]
    for name, fn in tests:
        try:
            fn()
            print(f"PASS {name}")
        except Exception as e:
            failures += 1
            print(f"FAIL {name}: {e}")
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    raise SystemExit(1 if failures else 0)
