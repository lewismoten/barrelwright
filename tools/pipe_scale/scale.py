"""
scale.py — acoustics-based pipe scaling.

Implements the formulas documented in
docs/research/02-pipe-acoustics-and-scaling.md. No dimension here is copied
from any plan set; every number is derived from the open/stopped pipe
resonance equations and a configurable geometric width scale.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
import math

SPEED_OF_SOUND_MM_S = 343_000.0  # ~20C, dry air


def frequency_for_midi(note: int) -> float:
    """Equal-temperament frequency for a MIDI note number (A4=69=440Hz)."""
    return 440.0 * (2.0 ** ((note - 69) / 12.0))


@dataclass
class ScaleConfig:
    base_width_mm: float
    halving_interval_semitones: float
    min_width_mm: float = 10.0
    max_width_mm: float = 70.0
    cutup_fraction: float = 0.25
    foot_allowance_mm: float = 25.0
    cap_overlap_mm: float = 15.0
    voicing_margin: float = 0.08
    stop_below_midi: int | None = None
    languid_thickness_mm: float = 1.5  # see docs/design/08-...md item 1 (registration rabbet)

    @classmethod
    def from_dict(cls, d: dict) -> "ScaleConfig":
        known = {f: d[f] for f in cls.__dataclass_fields__ if f in d}
        return cls(**known)


@dataclass
class PipeSpec:
    midi_note: int
    note_name: str
    frequency_hz: float
    stopped: bool
    width_mm: float
    depth_mm: float
    mouth_width_mm: float
    cutup_mm: float
    sounding_length_mm: float
    total_length_mm: float
    foot_bore_mm: float
    cap_or_open: str
    languid_thickness_mm: float = 0.0
    windway_gap_mm: float = 0.0


_NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def midi_to_name(note: int) -> str:
    name = _NOTE_NAMES[note % 12]
    octave = note // 12 - 1
    return f"{name}{octave}"


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def choose_stop_below(notes: list[int], configured: int | None) -> int:
    """Default split: lowest ~1/3 of the configured note list is stopped."""
    if configured is not None:
        return configured
    if not notes:
        return 0
    ordered = sorted(notes)
    idx = max(0, len(ordered) // 3 - 1)
    return ordered[idx] + 1


def width_for_note(note: int, lowest_note: int, cfg: ScaleConfig) -> float:
    semitones_above_lowest = note - lowest_note
    raw = cfg.base_width_mm * (2.0 ** (-(semitones_above_lowest) / cfg.halving_interval_semitones))
    return clamp(raw, cfg.min_width_mm, cfg.max_width_mm)


def windway_gap_for_pipe(width_mm: float, cutup_mm: float) -> float:
    """
    Windway gap, scaled from the pipe's own mouth width — a dedicated,
    computed value rather than the traditional eyeballed shim (see
    docs/design/08-engraving-joints-and-voicing-registration.md item 2).
    This is a conservative engineering ratio (roughly 1/10th of cut-up),
    not a value taken from any plan set; still subject to real voicing on
    the tuning jig. Clamped to a sane, cuttable-from-cardboard range.
    """
    gap = cutup_mm * 0.10
    return clamp(gap, 0.3, 3.0)


def foot_bore_for_width(width_mm: float) -> float:
    """
    Minimum feed bore, scaled from pipe width. Wider pipes need more air;
    this is a conservative engineering estimate (bore grows slower than
    width so very large pipes don't demand unreasonably thick hose), not a
    value taken from any plan set. Clamped to a sane buildable range.
    """
    bore = 2.5 + width_mm * 0.12
    return clamp(bore, 3.0, 14.0)


def compute_pipe(note: int, notes: list[int], cfg: ScaleConfig) -> PipeSpec:
    lowest = min(notes)
    stop_below = choose_stop_below(notes, cfg.stop_below_midi)
    stopped = note < stop_below

    freq = frequency_for_midi(note)
    width = width_for_note(note, lowest, cfg)
    depth = width  # square cross-section, per the flat-panel design choice

    if stopped:
        sounding_length = SPEED_OF_SOUND_MM_S / (4.0 * freq) - 0.3 * width
    else:
        sounding_length = SPEED_OF_SOUND_MM_S / (2.0 * freq) - 0.6 * width
    sounding_length = max(sounding_length, width * 1.5)  # floor: never shorter than geometrically sane

    mouth_width = width
    cutup = mouth_width * cfg.cutup_fraction

    extra = cfg.cap_overlap_mm if stopped else 0.0
    total_length = sounding_length * (1.0 + cfg.voicing_margin) + cutup + cfg.foot_allowance_mm + extra

    return PipeSpec(
        midi_note=note,
        note_name=midi_to_name(note),
        frequency_hz=round(freq, 3),
        stopped=stopped,
        width_mm=round(width, 2),
        depth_mm=round(depth, 2),
        mouth_width_mm=round(mouth_width, 2),
        cutup_mm=round(cutup, 2),
        sounding_length_mm=round(sounding_length, 2),
        total_length_mm=round(total_length, 2),
        foot_bore_mm=round(foot_bore_for_width(width), 2),
        cap_or_open="stopped" if stopped else "open",
        languid_thickness_mm=cfg.languid_thickness_mm,
        windway_gap_mm=round(windway_gap_for_pipe(width, cutup), 2),
    )


def compute_rank(notes: list[int], cfg: ScaleConfig) -> list[PipeSpec]:
    """Every pipe for the configured note list, lowest to highest."""
    return [compute_pipe(n, notes, cfg) for n in sorted(notes)]


def rank_to_dicts(rank: list[PipeSpec]) -> list[dict]:
    return [asdict(p) for p in rank]


def check_monotonic_cutup(rank: list[PipeSpec]) -> list[str]:
    """
    Sanity check from docs/research/05-known-failure-modes-and-lessons.md:
    cut-up should increase smoothly as pipes get larger. Flags any note
    where it doesn't (a config error, not a generator error, since the
    formula itself is monotonic by construction unless clamped at the
    width floor/ceiling).
    """
    warnings = []
    for prev, cur in zip(rank, rank[1:]):
        if cur.cutup_mm > prev.cutup_mm + 1e-9:
            # Notes run lowest->highest; width (and cutup) should *decrease*
            # going up in pitch, except where clamped at min/max width.
            at_clamp = cur.width_mm in (prev.width_mm,)
            if not at_clamp:
                warnings.append(
                    f"cut-up increased from note {prev.midi_note} to {cur.midi_note} "
                    f"going up in pitch ({prev.cutup_mm}mm -> {cur.cutup_mm}mm) — check width clamps"
                )
    return warnings
