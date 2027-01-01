"""Tests for spool_box.py — run with: python3 tools/program_reader/tests/test_spool_box.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from program_reader.spool_box import (
    SpoolBoxConfig, min_core_diameter_mm, check_core_bend_radius,
    wound_diameter_mm, compute_spool, compute_box,
    label_lines, spool_end_disc_svg, core_wrap_svg, roll_box_svg,
)
from pipe_scale.svg_export import JointOptions


def test_min_core_diameter_scales_with_bend_radius():
    d1 = min_core_diameter_mm(25.0)
    d2 = min_core_diameter_mm(50.0)
    assert d2 > d1
    assert d1 == 2.0 * 25.0 * 1.1


def test_check_core_bend_radius_flags_too_tight_core():
    warnings = check_core_bend_radius(core_diameter_mm=10.0, min_bend_radius_mm=25.0)
    assert warnings
    assert "minimum bend radius" in warnings[0]


def test_check_core_bend_radius_clean_for_safe_core():
    warnings = check_core_bend_radius(core_diameter_mm=60.0, min_bend_radius_mm=25.0)
    assert warnings == []


def test_wound_diameter_matches_closed_form_area_relationship():
    # pi/4 * (D_out^2 - D_core^2) = L * t  ->  verify both sides agree
    core = 50.0
    t = 0.25
    length = 2000.0
    d_out = wound_diameter_mm(length, core, t)
    area_from_diam = math.pi / 4.0 * (d_out ** 2 - core ** 2)
    area_from_length = length * t
    assert abs(area_from_diam - area_from_length) < 1e-6


def test_wound_diameter_grows_with_roll_length():
    core = 50.0
    t = 0.25
    short = wound_diameter_mm(500.0, core, t)
    long_ = wound_diameter_mm(5000.0, core, t)
    assert long_ > short > core


def test_compute_spool_end_disc_includes_flange_margin():
    cfg = SpoolBoxConfig(flange_margin_mm=6.0, min_bend_radius_mm=20.0, roll_material_thickness_mm=0.25)
    spool = compute_spool(roll_length_mm=1500.0, roll_width_mm=140.0, cfg=cfg)
    assert spool.end_disc_diameter_mm == round(spool.wound_diameter_mm + 2 * 6.0, 2)
    assert spool.roll_width_mm == 140.0


def test_compute_spool_honors_explicit_core_diameter_override():
    cfg = SpoolBoxConfig(min_bend_radius_mm=20.0)
    default_spool = compute_spool(1000.0, 140.0, cfg)
    overridden = compute_spool(1000.0, 140.0, cfg, core_diameter_mm=100.0)
    assert overridden.core_diameter_mm == 100.0
    assert overridden.core_diameter_mm != default_spool.core_diameter_mm


def test_compute_box_fits_spool_with_clearance():
    cfg = SpoolBoxConfig(material_thickness_mm=3.0, box_clearance_mm=8.0, min_bend_radius_mm=20.0)
    spool = compute_spool(1500.0, 140.0, cfg)
    box = compute_box(spool, cfg)
    # box interior (excluding walls) must be at least the wound diameter
    interior = box.width_mm - 2 * box.wall_thickness_mm
    assert interior >= spool.wound_diameter_mm
    assert box.length_mm >= spool.roll_width_mm
    assert box.width_mm == box.height_mm  # square cross-section by construction


def test_label_lines_includes_title_duration_and_note_count_scale():
    lines = label_lines("My Tune", 89.0, 20, 140.0)
    assert lines[0] == "My Tune"
    assert lines[1] == "1:29"
    assert lines[2] == "20-note / 140mm"


def test_label_lines_omits_duration_when_none():
    lines = label_lines("Test roll", None, 20, 140.0)
    assert len(lines) == 2
    assert lines[1] == "20-note / 140mm"


def test_spool_end_disc_svg_contains_labels_and_two_circles():
    cfg = SpoolBoxConfig(min_bend_radius_mm=20.0)
    spool = compute_spool(1500.0, 140.0, cfg)
    labels = label_lines("Test roll", None, 20, 140.0)
    svg = spool_end_disc_svg(spool, labels)
    assert svg.count("<circle") == 2  # outer disc + spindle bore
    for line in labels:
        assert line in svg


def test_core_wrap_svg_references_core_diameter():
    cfg = SpoolBoxConfig(min_bend_radius_mm=20.0)
    spool = compute_spool(1500.0, 140.0, cfg)
    svg = core_wrap_svg(spool)
    assert f"{spool.core_diameter_mm:.1f}mm" in svg


def test_roll_box_svg_straight_joint_has_six_panels():
    cfg = SpoolBoxConfig(min_bend_radius_mm=20.0)
    spool = compute_spool(1500.0, 140.0, cfg)
    box = compute_box(spool, cfg)
    labels = label_lines("Test roll", None, 20, 140.0)
    svg = roll_box_svg(box, labels)
    assert svg.count("<rect") == 6
    assert "straight (butt) cut" in svg


def test_roll_box_svg_finger_joint_uses_shared_joint_geometry():
    cfg = SpoolBoxConfig(material_thickness_mm=3.0, min_bend_radius_mm=20.0, tier="makerspace", joint_style="finger")
    spool = compute_spool(1500.0, 140.0, cfg)
    box = compute_box(spool, cfg)
    labels = label_lines("Test roll", None, 20, 140.0)
    joints = JointOptions(style="finger", material_thickness_mm=box.wall_thickness_mm)
    svg = roll_box_svg(box, labels, joints=joints)
    assert "finger joint" in svg
    assert "<polyline" in svg  # the shared finger-joint outline helper emits polylines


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
