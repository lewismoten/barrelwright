"""Tests for scale.py — run with: python3 -m pytest tests/ or python3 tests/test_scale.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from pipe_scale.scale import (
    frequency_for_midi, midi_to_name, width_for_note, compute_pipe,
    compute_rank, check_monotonic_cutup, ScaleConfig, SPEED_OF_SOUND_MM_S,
    windway_gap_for_pipe,
)
from pipe_scale.svg_export import (
    helmholtz_dot_label, finger_count_for_edge, finger_edge_path, JointOptions,
    pipe_panels_svg, EngraveOptions, windway_shim_svg, hose_collar_svg,
    net_layout, pipe_net_svg, CARDBOARD_TAB_MM,
)


def test_frequency_a4_is_440():
    assert abs(frequency_for_midi(69) - 440.0) < 1e-9


def test_frequency_octave_doubles():
    assert abs(frequency_for_midi(81) / frequency_for_midi(69) - 2.0) < 1e-9


def test_midi_to_name():
    assert midi_to_name(69) == "A4"
    assert midi_to_name(60) == "C4"


def test_width_clamped_to_bounds():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10, min_width_mm=10, max_width_mm=70)
    assert width_for_note(57, 57, cfg) == 70  # lowest note = base width, no clamp needed
    assert width_for_note(57 + 100, 57, cfg) == 10  # far above range clamps to floor


def test_stopped_pipe_roughly_half_length_of_open_same_pitch():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10, stop_below_midi=200)
    stopped = compute_pipe(60, [60], cfg)
    cfg_open = ScaleConfig(base_width_mm=70, halving_interval_semitones=10, stop_below_midi=0)
    open_pipe = compute_pipe(60, [60], cfg_open)
    assert stopped.stopped is True
    assert open_pipe.stopped is False
    ratio = open_pipe.sounding_length_mm / stopped.sounding_length_mm
    assert 1.6 < ratio < 2.4  # should be close to 2x, loosened for end-correction differences


def test_compute_rank_sorted_and_monotonic_width():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10)
    notes = [72, 60, 64, 67]
    rank = compute_rank(notes, cfg)
    assert [p.midi_note for p in rank] == sorted(notes)
    for a, b in zip(rank, rank[1:]):
        assert a.width_mm >= b.width_mm  # width should not increase going up in pitch


def test_no_monotonic_cutup_warnings_for_default_example():
    import json
    cfg_path = Path(__file__).resolve().parent.parent.parent.parent / "config" / "examples" / "20-note-cardboard.json"
    cfg = json.loads(cfg_path.read_text())
    scale_cfg = ScaleConfig.from_dict(cfg["scale"])
    rank = compute_rank(cfg["notes"], scale_cfg)
    assert check_monotonic_cutup(rank) == []


def test_sounding_length_matches_pitch_formula():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10, stop_below_midi=0)
    p = compute_pipe(69, [69], cfg)  # A4, open, 440Hz
    expected = SPEED_OF_SOUND_MM_S / (2 * 440.0) - 0.6 * p.width_mm
    assert abs(p.sounding_length_mm - expected) < 0.01


# --- Engraving / joints / voicing registration (docs/design/08-...md) ------

def test_svg_panels_are_outline_only_no_fill():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10)
    p = compute_pipe(60, [60], cfg)
    svg = pipe_panels_svg(p)
    assert 'fill="none"' in svg
    # every <rect ...> (panel/cut geometry) must carry fill="none" — text
    # labels legitimately have their own fill color, that's not the bug
    import re
    for rect_tag in re.findall(r"<rect [^>]*/>", svg):
        assert 'fill="none"' in rect_tag, rect_tag


def test_helmholtz_dot_label_reference_octave_has_no_dots():
    assert helmholtz_dot_label("C4") == "C"
    assert helmholtz_dot_label("C5") == "C\u0307"
    assert helmholtz_dot_label("C6") == "C\u0307\u0307"
    assert helmholtz_dot_label("C3") == "C\u0323"
    assert helmholtz_dot_label("F#5") == "F\u0307#"


def test_engrave_defaults_match_design_doc():
    opts = EngraveOptions()
    assert opts.foot_note is True
    assert opts.front_flourish is False
    assert opts.back_id is True
    assert opts.joint_marks is True


def test_engrave_toggles_change_svg_output():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10)
    p = compute_pipe(60, [60], cfg)
    svg_default = pipe_panels_svg(p)
    assert "MIDI 60" in svg_default  # back-ID on by default
    svg_no_back = pipe_panels_svg(p, engrave=EngraveOptions(back_id=False))
    assert "MIDI 60" not in svg_no_back
    svg_flourish = pipe_panels_svg(p, engrave=EngraveOptions(front_flourish=True))
    assert "polyline" in svg_flourish
    svg_no_flourish = pipe_panels_svg(p)
    assert "polyline" not in svg_no_flourish


def test_finger_count_is_always_odd_and_at_least_three():
    for edge_len in (20, 55.3, 120, 9):
        count = finger_count_for_edge(edge_len, 3.0)
        assert count % 2 == 1
        assert count >= 3


def test_finger_joint_kerf_compensation_grows_tabs_shrinks_slots():
    joints = JointOptions(style="finger", material_thickness_mm=3.0, kerf_mm=0.2)
    segs = finger_edge_path(30.0, joints)
    base = 30.0 / finger_count_for_edge(30.0, 3.0)
    for seg_len, is_tab in segs:
        if is_tab:
            assert seg_len > base
        else:
            assert seg_len < base


def test_windway_gap_grows_with_cutup_and_is_clamped():
    assert windway_gap_for_pipe(50, 1.0) == 0.3  # clamped to floor
    assert abs(windway_gap_for_pipe(50, 20.0) - 2.0) < 1e-9
    assert windway_gap_for_pipe(50, 100.0) == 3.0  # clamped to ceiling


def test_windway_shim_and_hose_collar_svgs_reference_pipe_values():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10)
    p = compute_pipe(60, [60], cfg)
    shim = windway_shim_svg(p)
    assert f"gap {p.windway_gap_mm}mm" in shim
    collar = hose_collar_svg(p)
    assert f"bore {p.foot_bore_mm}mm" in collar
    assert "STL exporter" in collar  # honestly flags the 3D-geometry gap


# --- Cardboard folded-net layout (trash tier) -------------------------------

def test_net_layout_total_width_is_four_faces_plus_one_seam_tab():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10)
    p = compute_pipe(60, [60], cfg)  # square cross-section: width == depth
    layout = net_layout(p, tab_mm=3.0)
    # front + right + back + left + the single seam tab, no per-panel
    # overlap/joint allowance anywhere else (that's the whole point: one
    # seam, not four).
    expected_width = p.width_mm + p.depth_mm + p.width_mm + p.depth_mm + 3.0
    assert abs(layout["total_width"] - expected_width) < 1e-9


def test_net_layout_total_height_is_full_pipe_length_plus_base_flap():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10)
    p = compute_pipe(60, [60], cfg)
    layout = net_layout(p, tab_mm=3.0)
    expected_flap_h = min(p.width_mm, p.depth_mm) * 0.5
    assert abs(layout["flap_h"] - expected_flap_h) < 1e-9
    assert abs(layout["body_h"] - p.total_length_mm) < 1e-9
    assert abs(layout["total_height"] - (p.total_length_mm + expected_flap_h)) < 1e-9


def test_net_layout_fold_line_positions_match_face_boundaries():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10)
    p = compute_pipe(72, [60, 72], cfg)
    layout = net_layout(p, tab_mm=3.0)
    w, d = p.width_mm, p.depth_mm
    # front|right, right|back, back|left, left|seam-tab
    expected = [w, w + d, w + d + w, w + d + w + d]
    for actual, exp in zip(layout["fold_x"], expected):
        assert abs(actual - exp) < 1e-9
    # the last fold line is also where the seam tab starts
    assert abs(layout["seam_x"] - layout["fold_x"][-1]) < 1e-9


def test_net_layout_single_seam_tab_size_is_passed_through():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10)
    p = compute_pipe(60, [60], cfg)
    layout = net_layout(p, tab_mm=CARDBOARD_TAB_MM)
    assert layout["seam_tab_mm"] == CARDBOARD_TAB_MM
    # exactly one seam's worth of extra material in the whole net — not
    # four joint allowances like the rigid multi-panel layout would add.
    bare_perimeter = p.width_mm + p.depth_mm + p.width_mm + p.depth_mm
    assert abs(layout["total_width"] - bare_perimeter - CARDBOARD_TAB_MM) < 1e-9


def test_net_svg_has_exactly_one_seam_and_no_abcd_joint_letters():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10)
    p = compute_pipe(60, [60], cfg)
    svg = pipe_net_svg(p)
    assert svg.count('fill="brown"') == 2  # one "S" mark at each side of the one seam
    assert "ONE seam" in svg


def test_net_svg_always_includes_seal_the_inside_note():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10)
    p = compute_pipe(60, [60], cfg)
    svg = pipe_net_svg(p)
    assert "SEAL THE INSIDE" in svg
    assert "docs/design/03-materials-matrix.md" in svg


def test_net_svg_foot_note_and_back_id_move_to_back_face_flap():
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10)
    p = compute_pipe(60, [60], cfg)
    svg_on = pipe_net_svg(p, engrave=EngraveOptions(foot_note=True, back_id=True))
    svg_off = pipe_net_svg(p, engrave=EngraveOptions(foot_note=False, back_id=False))
    dot_label = helmholtz_dot_label(p.note_name)
    assert f">{dot_label}<" in svg_on
    assert f">{dot_label}<" not in svg_off
    assert "MIDI" in svg_on and "MIDI" not in svg_off
    # no separate "foot" panel rectangle/label exists in this layout
    assert "foot" not in svg_on.lower().replace("windway", "").replace("footprint", "")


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
