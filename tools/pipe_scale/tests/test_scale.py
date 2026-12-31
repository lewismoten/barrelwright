"""Tests for scale.py — run with: python3 -m pytest tests/ or python3 tests/test_scale.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from pipe_scale.scale import (
    frequency_for_midi, midi_to_name, width_for_note, compute_pipe,
    compute_rank, check_monotonic_cutup, ScaleConfig, SPEED_OF_SOUND_MM_S,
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
