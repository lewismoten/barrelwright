"""
analyze.py -- note-selection optimization analysis for Barrelwright.

Answers one question honestly: given a real, cited sample of public-domain
tunes (accompaniments/catalog.json + tools/program_reader/tunes/*.json),
which N-note set (default N=20, matching the existing Carl Frei/Raffin
Busker scale already used as this project's default -- see
config/examples/20-note-cardboard.json's `notes` list and
docs/design/01-configuration-model.md) best covers the melodic AND
harmonic (chord-tone) content of that sample?

This module integrates with the *existing* note-config format (a plain
list of MIDI note numbers, see docs/design/01-configuration-model.md) --
it does not invent a new note-set representation. A candidate "scale" is
just a `list[int]` of MIDI note numbers, exactly like `config.notes`.

Methodology (explicit, so the result can be judged rather than trusted):
1. Load every sample tune's note events (list of {"midi": int, "beats":
   float} dicts, the tools/program_reader/tunes/*.json shape).
2. Build a *pitch-class* histogram weighted by how often each pitch class
   (0-11, i.e. note name ignoring octave) actually occurs across the
   sample's note events.
3. "Melodic coverage" of a candidate note set = fraction of individual
   note events in the sample whose pitch class is present in the
   candidate set's pitch classes.
4. "Harmonic coverage" = fraction of *chords* (2+ notes sounding at the
   same position in the same tune) whose tones are *all* present in the
   candidate set's pitch classes. Chords are detected by grouping note
   events at the same cumulative beat position within one tune.
5. The standard-compatible scale is whatever is literally in
   config/examples/20-note-cardboard.json's `notes` list (the existing
   Busker scale), loaded from that file -- not re-typed here, so this
   script can never silently drift from the real default if that config
   changes.
6. The "optimized" candidate of the same *size* is built by ranking all
   12 chromatic pitch classes by their weighted frequency in the sample,
   then populating the same physical register (same min/max MIDI note as
   the standard scale, so the comparison is apples-to-apples for a
   physical rank of pipes spanning the same range) with the
   highest-ranked pitch classes' actual chromatic instances, trimming at
   the edges of that register until reaching exactly N notes.

This is ONE reasonable, clearly-documented method, not the only possible
one -- any coverage number this script reports is specific to the sample
corpus and this scoring method, not a universal musicological claim (see
docs/research/08-note-selection-optimization.md).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json


# --- Pure, testable scoring logic (no I/O, no MIDI file parsing) ------

def pitch_class(midi_note: int) -> int:
    """MIDI note number -> pitch class 0-11 (0 = C, 1 = C#/Db, ...)."""
    return midi_note % 12


def pitch_class_histogram(notes: list[int]) -> dict[int, int]:
    """Weighted count of each pitch class (0-11) across a flat list of
    MIDI note numbers. Silent/empty input returns an all-zero histogram
    for all 12 classes (never a missing key), so callers can rank/compare
    safely."""
    hist = {pc: 0 for pc in range(12)}
    for n in notes:
        hist[pitch_class(n)] += 1
    return hist


def candidate_pitch_classes(candidate_notes: list[int]) -> set[int]:
    return {pitch_class(n) for n in candidate_notes}


def melodic_coverage(candidate_notes: list[int], sample_notes: list[int]) -> float:
    """Fraction of individual note events in `sample_notes` whose pitch
    class is covered by `candidate_notes`. Returns 0.0 for an empty
    sample (defined, not a ZeroDivisionError) rather than raising."""
    if not sample_notes:
        return 0.0
    classes = candidate_pitch_classes(candidate_notes)
    covered = sum(1 for n in sample_notes if pitch_class(n) in classes)
    return covered / len(sample_notes)


def harmonic_coverage(candidate_notes: list[int], chords: list[list[int]]) -> float:
    """Fraction of chords (each a list of simultaneous MIDI notes) whose
    every tone's pitch class is covered by `candidate_notes`. A chord is
    "covered" only if ALL of its tones are playable -- a half-covered
    chord on a barrel organ is still a wrong-sounding chord. Returns 0.0
    for no chords (defined, not a ZeroDivisionError)."""
    if not chords:
        return 0.0
    classes = candidate_pitch_classes(candidate_notes)
    covered = sum(
        1 for chord in chords
        if all(pitch_class(n) in classes for n in chord)
    )
    return covered / len(chords)


def rank_pitch_classes_by_frequency(histogram: dict[int, int]) -> list[int]:
    """Pitch classes 0-11 sorted by descending weighted frequency, ties
    broken by ascending pitch-class number (deterministic, no hidden
    randomness)."""
    return sorted(range(12), key=lambda pc: (-histogram.get(pc, 0), pc))


def build_optimized_scale(histogram: dict[int, int], low: int, high: int, size: int) -> list[int]:
    """Build a `size`-note MIDI scale spanning [low, high] inclusive
    (the SAME register as the scale being compared against, so pipe
    count/case size are held constant -- only WHICH pitch classes are
    chosen changes) by adding whole octave-cycles of pitch classes in
    descending-frequency order until `size` is reached or exceeded, then
    trimming the lowest-priority class's highest-register instances
    first (keep more of the highest-frequency classes, drop excess from
    the lowest-ranked class admitted) down to exactly `size`.

    Raises ValueError if the register can't possibly hold `size` distinct
    MIDI notes (same validation spirit as docs/design/01-configuration-
    model.md's 'ascending/unique notes' check).
    """
    span = list(range(low, high + 1))
    if size > len(span):
        raise ValueError(
            f"size ({size}) exceeds the number of distinct MIDI notes "
            f"available in [{low}, {high}] ({len(span)})"
        )
    if size <= 0:
        return []

    ranked = rank_pitch_classes_by_frequency(histogram)
    chosen: list[int] = []
    for pc in ranked:
        instances = [n for n in span if pitch_class(n) == pc]
        if not instances:
            continue
        if len(chosen) + len(instances) <= size:
            chosen.extend(instances)
        else:
            remaining = size - len(chosen)
            if remaining <= 0:
                break
            # Trim this (lowest-priority-admitted) class's own instances
            # evenly from both register extremes rather than arbitrarily
            # from one end, so the trimmed scale still spans the full
            # register instead of collapsing toward one side.
            keep = _trim_to_center(instances, remaining)
            chosen.extend(keep)
            break
        if len(chosen) == size:
            break
    return sorted(chosen)


def _trim_to_center(instances: list[int], keep_n: int) -> list[int]:
    """Drop instances alternately from the low and high ends until only
    `keep_n` remain, keeping the middle ones -- a simple, documented,
    non-cherry-picked tie-break rule."""
    instances = sorted(instances)
    while len(instances) > keep_n:
        if len(instances) % 2 == 0:
            instances.pop()
        else:
            instances.pop(0)
    return instances


# --- Chord detection from a tune's note-event list ---------------------

def extract_chords(tune_notes: list[dict]) -> list[list[int]]:
    """Group a tune's {"midi", "beats"} events by cumulative beat
    position (the same running-offset model tools/program_reader/roll.py
    uses for simultaneous notes) and return only the groups with 2+
    notes -- those are the chords for harmonic-coverage scoring. A
    purely monophonic tune (most of this sample) legitimately returns an
    empty list; callers must treat that as "no chord data", not an
    error."""
    groups: dict[float, list[int]] = {}
    cumulative = 0.0
    for n in tune_notes:
        groups.setdefault(round(cumulative, 6), []).append(n["midi"])
        cumulative += n.get("beats", 1.0)
    return [notes for notes in groups.values() if len(notes) >= 2]


# --- Loading real sample data (I/O, kept separate from the pure logic) -

@dataclass
class TuneSample:
    tune_id: str
    title: str
    notes: list[int]        # flat melodic pitch sequence
    chords: list[list[int]]  # simultaneous-note groups, if any


def load_tune_file(path: Path) -> TuneSample:
    data = json.loads(path.read_text())
    tune_notes = data["notes"]
    flat = [n["midi"] for n in tune_notes]
    chords = extract_chords(tune_notes)
    return TuneSample(tune_id=path.stem, title=data.get("title", path.stem), notes=flat, chords=chords)


def load_catalog_samples(repo_root: Path) -> list[TuneSample]:
    """Load every catalogued tune that actually HAS a tune_file (some
    catalog entries are metadata-only -- no transcription yet -- and are
    correctly skipped here, not padded with invented notes)."""
    catalog = json.loads((repo_root / "accompaniments" / "catalog.json").read_text())
    samples = []
    for entry in catalog["tunes"]:
        if entry.get("tune_file"):
            samples.append(load_tune_file(repo_root / entry["tune_file"]))
    return samples


def load_standard_busker_scale(repo_root: Path) -> list[int]:
    """The real, already-shipped default -- read from the actual example
    config, never re-typed/hardcoded here, so this can't silently drift
    from docs/design/01-configuration-model.md's documented default."""
    cfg = json.loads((repo_root / "config" / "examples" / "20-note-cardboard.json").read_text())
    return sorted(cfg["notes"])


def load_real_chords_from_midi(repo_root: Path) -> tuple[list[list[int]], list[str]]:
    """Real harmonic/chord-tone data, straight from the cited Mutopia MIDI
    source files in accompaniments/source_midi/ (both hands combined,
    grouped by exact tick) -- NOT from the monophonic tune_file melody
    lines, which intentionally keep only the top note of any simultaneous
    cluster (see to_tune_notes's docstring-equivalent comment where those
    files were generated). This is the only source of genuine harmonic
    content in this analysis; tunes with no source_midi_file (the
    manually-transcribed folk melodies) contribute no chord data, which
    is an honest limitation of the sample, not an error -- see
    docs/research/08-note-selection-optimization.md.

    Requires `mido` (optional dependency, per this project's own stated
    "stdlib plus optionally music21/mido" scope). Returns
    (chords, warnings) -- if mido isn't installed, returns ([], [a
    warning string]) rather than raising, so the rest of the analysis
    still runs on melodic data alone.
    """
    midi_dir = repo_root / "accompaniments" / "source_midi"
    if not midi_dir.is_dir():
        return [], [f"no {midi_dir} directory found -- skipping harmonic analysis"]
    try:
        import mido
    except ImportError:
        # mido was installed to the user site-packages dir but this
        # interpreter's default sys.path may not include it (observed in
        # this project's sandbox) -- try that one known location before
        # giving up, so a genuinely-installed mido isn't reported missing.
        import sys
        fallback = str(Path.home() / ".local" / "lib" / f"python{sys.version_info.major}.{sys.version_info.minor}" / "site-packages")
        if fallback not in sys.path:
            sys.path.insert(0, fallback)
        try:
            import mido
        except ImportError:
            return [], [
                "mido is not installed -- skipping harmonic/chord-tone analysis "
                "(melodic coverage below is still computed from real data; "
                "run `pip install mido` to also get real chord-tone coverage)"
            ]

    all_chords: list[list[int]] = []
    warnings: list[str] = []
    for midi_path in sorted(midi_dir.glob("*.mid")):
        try:
            mid = mido.MidiFile(str(midi_path))
        except Exception as exc:  # pragma: no cover - defensive, reported not hidden
            warnings.append(f"{midi_path.name}: failed to parse ({exc})")
            continue
        # Combine every track's note-on events, each at its absolute tick
        # position (both hands -- melody track AND accompaniment track --
        # since a real chord in these marches/rags is usually a melody
        # note over a left-hand triad, not simultaneous notes within one
        # hand alone).
        by_tick: dict[int, list[int]] = {}
        for track in mid.tracks:
            t = 0
            for msg in track:
                t += msg.time
                if msg.type == "note_on" and msg.velocity > 0:
                    by_tick.setdefault(t, []).append(msg.note)
        for tick, notes in by_tick.items():
            if len(set(notes)) >= 2:
                all_chords.append(sorted(set(notes)))
    return all_chords, warnings


# --- Top-level analysis --------------------------------------------------

@dataclass
class AnalysisResult:
    sample_tune_count: int
    total_note_events: int
    total_chords: int
    chord_warnings: list[str]
    standard_scale: list[int]
    optimized_scale: list[int]
    standard_melodic_coverage: float
    optimized_melodic_coverage: float
    standard_harmonic_coverage: float
    optimized_harmonic_coverage: float
    pitch_class_histogram: dict[int, int]
    per_tune_melodic_coverage: dict[str, float]


def run_analysis(repo_root: Path, scale_size: int = 20) -> AnalysisResult:
    samples = load_catalog_samples(repo_root)
    standard_scale = load_standard_busker_scale(repo_root)
    low, high = min(standard_scale), max(standard_scale)

    all_notes: list[int] = []
    per_tune_melodic: dict[str, float] = {}
    for s in samples:
        all_notes.extend(s.notes)
        per_tune_melodic[s.tune_id] = melodic_coverage(standard_scale, s.notes)

    all_chords, chord_warnings = load_real_chords_from_midi(repo_root)

    histogram = pitch_class_histogram(all_notes)
    optimized_scale = build_optimized_scale(histogram, low, high, scale_size)

    return AnalysisResult(
        sample_tune_count=len(samples),
        total_note_events=len(all_notes),
        total_chords=len(all_chords),
        chord_warnings=chord_warnings,
        standard_scale=standard_scale,
        optimized_scale=optimized_scale,
        standard_melodic_coverage=melodic_coverage(standard_scale, all_notes),
        optimized_melodic_coverage=melodic_coverage(optimized_scale, all_notes),
        standard_harmonic_coverage=harmonic_coverage(standard_scale, all_chords),
        optimized_harmonic_coverage=harmonic_coverage(optimized_scale, all_chords),
        pitch_class_histogram=histogram,
        per_tune_melodic_coverage=per_tune_melodic,
    )


PITCH_CLASS_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent.parent
    result = run_analysis(repo_root)

    print(f"Sample: {result.sample_tune_count} tunes, {result.total_note_events} note events, "
          f"{result.total_chords} chords (2+ simultaneous notes)")
    for w in result.chord_warnings:
        print(f"  [chord data] {w}")
    print(f"\nStandard Busker scale ({len(result.standard_scale)} notes): {result.standard_scale}")
    print(f"Optimized scale ({len(result.optimized_scale)} notes):        {result.optimized_scale}")

    print("\nPitch-class weighted frequency across the sample (descending):")
    for pc in rank_pitch_classes_by_frequency(result.pitch_class_histogram):
        count = result.pitch_class_histogram[pc]
        total = sum(result.pitch_class_histogram.values()) or 1
        print(f"  {PITCH_CLASS_NAMES[pc]:>2}: {count:5d}  ({100*count/total:5.1f}%)")

    print(f"\nMelodic coverage  -- standard: {100*result.standard_melodic_coverage:5.1f}%   "
          f"optimized: {100*result.optimized_melodic_coverage:5.1f}%")
    print(f"Harmonic coverage -- standard: {100*result.standard_harmonic_coverage:5.1f}%   "
          f"optimized: {100*result.optimized_harmonic_coverage:5.1f}%")

    print("\nPer-tune melodic coverage (standard scale):")
    for tune_id, cov in sorted(result.per_tune_melodic_coverage.items(), key=lambda kv: kv[1]):
        print(f"  {tune_id:<40s} {100*cov:5.1f}%")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
