"""Tests for wind_system/sizing.py.

Run with: python3 tools/wind_system/tests/test_sizing.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from pipe_scale.scale import ScaleConfig, compute_pipe
from wind_system.sizing import (
    jet_velocity_m_s, pipe_flue_area_m2, pipe_flow_rate_m3_s, m3_s_to_lpm,
    select_worst_case_chord, total_chord_flow_m3_s, size_bellows, size_reservoir,
    reservoir_resonance_hz, weighted_top_load_kg, compute_wind_sizing,
    mm_wc_to_pa, AIR_DENSITY_KG_M3,
)

EXAMPLES = Path(__file__).resolve().parent.parent.parent.parent / "config" / "examples"


def _pipe(note, width_mm=70.0, windway_gap_mm=None):
    cfg = ScaleConfig(base_width_mm=width_mm, halving_interval_semitones=1000, stop_below_midi=0)
    p = compute_pipe(note, [note], cfg)
    if windway_gap_mm is not None:
        p.windway_gap_mm = windway_gap_mm
    return p


# --- Basic physics sanity ---------------------------------------------------

def test_mm_wc_to_pa_known_value():
    # 1mm water column ~= 9.80665 Pa (rho_water * g * 1mm)
    assert abs(mm_wc_to_pa(1.0) - 9.80665) < 1e-6


def test_jet_velocity_increases_with_pressure():
    v_low = jet_velocity_m_s(10.0)
    v_high = jet_velocity_m_s(40.0)
    assert v_high > v_low
    # Bernoulli: v scales with sqrt(pressure) -> doubling pressure via 4x
    # should double velocity exactly.
    v_1 = jet_velocity_m_s(30.0)
    v_4 = jet_velocity_m_s(120.0)
    assert abs(v_4 / v_1 - 2.0) < 1e-9


def test_jet_velocity_matches_bernoulli_formula_directly():
    p_mm_wc = 30.0
    v = jet_velocity_m_s(p_mm_wc)
    expected = (2.0 * (p_mm_wc * 9.80665) / AIR_DENSITY_KG_M3) ** 0.5
    assert abs(v - expected) < 1e-9


# --- "doubling bore roughly doubles flow" -----------------------------------

def test_doubling_windway_gap_doubles_flow():
    p1 = _pipe(60, width_mm=70.0, windway_gap_mm=1.0)
    p2 = _pipe(60, width_mm=70.0, windway_gap_mm=2.0)
    f1 = pipe_flow_rate_m3_s(p1, 30.0)
    f2 = pipe_flow_rate_m3_s(p2, 30.0)
    assert abs(f2 / f1 - 2.0) < 1e-9  # flue area is linear in gap at fixed mouth width


def test_doubling_mouth_width_doubles_flow():
    p1 = _pipe(60, width_mm=35.0, windway_gap_mm=1.0)
    p2 = _pipe(60, width_mm=70.0, windway_gap_mm=1.0)
    f1 = pipe_flow_rate_m3_s(p1, 30.0)
    f2 = pipe_flow_rate_m3_s(p2, 30.0)
    assert abs(f2 / f1 - 2.0) < 1e-9  # flue area is linear in mouth width too


def test_larger_pipe_draws_more_air_than_smaller_at_same_pressure():
    small = _pipe(84, width_mm=12.0)
    big = _pipe(48, width_mm=70.0)
    assert pipe_flow_rate_m3_s(big, 30.0) > pipe_flow_rate_m3_s(small, 30.0)


def test_m3_s_to_lpm_conversion():
    assert abs(m3_s_to_lpm(1.0) - 60_000.0) < 1e-9


# --- Worst-case chord selection ---------------------------------------------

def test_select_worst_case_chord_picks_highest_flow_pipes():
    notes = [48, 60, 72, 84]
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10, stop_below_midi=0)
    from pipe_scale.scale import compute_rank
    rank = compute_rank(notes, cfg)
    chord = select_worst_case_chord(rank, 30.0, max_simultaneous_notes=2)
    assert len(chord) == 2
    # the two biggest-bore (lowest, widest) pipes should be chosen
    assert set(p.midi_note for p in chord) == {48, 60}


def test_select_worst_case_chord_none_means_all_pipes():
    notes = [48, 60, 72, 84]
    cfg = ScaleConfig(base_width_mm=70, halving_interval_semitones=10, stop_below_midi=0)
    from pipe_scale.scale import compute_rank
    rank = compute_rank(notes, cfg)
    chord = select_worst_case_chord(rank, 30.0, max_simultaneous_notes=None)
    assert len(chord) == 4


# --- More simultaneous pipes needs a bigger reservoir -----------------------

def test_more_simultaneous_pipes_needs_bigger_reservoir():
    p = _pipe(48, width_mm=70.0, windway_gap_mm=1.5)
    flow_one = total_chord_flow_m3_s([p], 30.0)
    flow_five = total_chord_flow_m3_s([p] * 5, 30.0)
    r_one = size_reservoir(flow_one)
    r_five = size_reservoir(flow_five)
    assert r_five.buffer_volume_m3 > r_one.buffer_volume_m3
    assert abs(r_five.buffer_volume_m3 / r_one.buffer_volume_m3 - 5.0) < 1e-9


def test_more_simultaneous_pipes_needs_bigger_bellows_displacement():
    p = _pipe(48, width_mm=70.0, windway_gap_mm=1.5)
    flow_one = total_chord_flow_m3_s([p], 30.0)
    flow_five = total_chord_flow_m3_s([p] * 5, 30.0)
    b_one = size_bellows(flow_one)
    b_five = size_bellows(flow_five)
    assert b_five.displacement_per_stroke_m3 > b_one.displacement_per_stroke_m3


# --- Crank speed / feeder count relationships --------------------------------

def test_faster_crank_needs_less_reservoir_buffer_but_more_bellows_throughput():
    p = _pipe(48, width_mm=70.0, windway_gap_mm=1.5)
    flow = total_chord_flow_m3_s([p] * 3, 30.0)
    slow = size_reservoir(flow, crank_rpm=30.0)
    fast = size_reservoir(flow, crank_rpm=120.0)
    # Faster cranking means feeders refill more often -> smaller buffer gap -> smaller reservoir needed
    assert fast.buffer_volume_m3 < slow.buffer_volume_m3

    slow_b = size_bellows(flow, crank_rpm=30.0)
    fast_b = size_bellows(flow, crank_rpm=120.0)
    # Same total average flow needed, but a slower crank must move more air
    # per individual stroke since each stroke covers a longer time window.
    assert slow_b.displacement_per_stroke_m3 > fast_b.displacement_per_stroke_m3


def test_more_feeders_means_smaller_buffer_gap():
    p = _pipe(48, width_mm=70.0, windway_gap_mm=1.5)
    flow = total_chord_flow_m3_s([p] * 3, 30.0)
    two = size_reservoir(flow, feeder_count=2)
    four = size_reservoir(flow, feeder_count=4)
    assert four.buffer_volume_m3 < two.buffer_volume_m3


# --- Resonance / weighted-top sanity checks ----------------------------------

def test_reservoir_resonance_matches_formula():
    h, p = 150.0, 30.0
    expected = 1882.0 / (h * p) ** 0.5
    assert abs(reservoir_resonance_hz(h, p) - expected) < 1e-9


def test_taller_reservoir_has_lower_resonance():
    assert reservoir_resonance_hz(300.0, 30.0) < reservoir_resonance_hz(100.0, 30.0)


def test_weighted_top_load_scales_with_area_and_pressure():
    base = weighted_top_load_kg(0.1, 30.0)
    double_area = weighted_top_load_kg(0.2, 30.0)
    double_pressure = weighted_top_load_kg(0.1, 60.0)
    assert abs(double_area / base - 2.0) < 1e-9
    assert abs(double_pressure / base - 2.0) < 1e-9


# --- Full report against a real example config -------------------------------

def test_compute_wind_sizing_against_cardboard_example():
    cfg = json.loads((EXAMPLES / "20-note-cardboard.json").read_text())
    report = compute_wind_sizing(cfg)
    assert report.pipe_count == 20
    assert report.pressure_mm_wc == 30
    # config sets max_simultaneous_notes == pipe count -> worst case is all pipes
    assert report.chord_pipe_count == 20
    assert report.total_chord_flow_m3_s > 0
    assert report.bellows.displacement_per_stroke_m3 > 0
    assert report.reservoir.buffer_volume_m3 > 0


def test_compute_wind_sizing_fewer_simultaneous_notes_smaller_reservoir():
    cfg = json.loads((EXAMPLES / "20-note-cardboard.json").read_text())
    cfg_small = json.loads(json.dumps(cfg))
    cfg_small["wind"]["max_simultaneous_notes"] = 4
    report_all = compute_wind_sizing(cfg)
    report_small = compute_wind_sizing(cfg_small)
    assert report_small.chord_pipe_count == 4
    assert report_small.reservoir.buffer_volume_m3 < report_all.reservoir.buffer_volume_m3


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
