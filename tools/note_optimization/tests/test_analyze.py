"""
Unit tests for the coverage-SCORING logic in analyze.py -- deliberately
synthetic/crafted test fixtures, never real song data (the task's own
caution: test the *math*, not whether a particular real tune happens to
come out a certain way). Run with: python3 -m pytest tools/note_optimization/tests/
or: python3 -m unittest tools.note_optimization.tests.test_analyze
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))  # allow `from note_optimization import ...`

from note_optimization.analyze import (
    pitch_class, pitch_class_histogram, candidate_pitch_classes,
    melodic_coverage, harmonic_coverage, rank_pitch_classes_by_frequency,
    build_optimized_scale, extract_chords, _trim_to_center,
)


class TestPitchClass(unittest.TestCase):
    def test_pitch_class_wraps_octaves(self):
        # C4 (60), C5 (72), C3 (48) all pitch class 0
        self.assertEqual(pitch_class(60), 0)
        self.assertEqual(pitch_class(72), 0)
        self.assertEqual(pitch_class(48), 0)

    def test_pitch_class_known_values(self):
        # A4 = 69 -> pitch class 9; A3 = 57 -> 9 as well (Busker scale's lowest note)
        self.assertEqual(pitch_class(69), 9)
        self.assertEqual(pitch_class(57), 9)
        self.assertEqual(pitch_class(61), 1)  # C#4


class TestHistogram(unittest.TestCase):
    def test_empty_input_gives_all_zero_histogram(self):
        hist = pitch_class_histogram([])
        self.assertEqual(set(hist.keys()), set(range(12)))
        self.assertTrue(all(v == 0 for v in hist.values()))

    def test_counts_weighted_by_occurrence(self):
        # Three C's (pc 0), one D (pc 2)
        hist = pitch_class_histogram([60, 72, 48, 62])
        self.assertEqual(hist[0], 3)
        self.assertEqual(hist[2], 1)
        self.assertEqual(sum(hist.values()), 4)


class TestCandidatePitchClasses(unittest.TestCase):
    def test_dedupes_across_octaves(self):
        classes = candidate_pitch_classes([60, 72, 84])  # all C, different octaves
        self.assertEqual(classes, {0})


class TestMelodicCoverage(unittest.TestCase):
    def test_full_coverage(self):
        # Candidate covers every pitch class present in the sample
        candidate = [60, 62, 64]  # C, D, E
        sample = [60, 62, 64, 60, 62]
        self.assertAlmostEqual(melodic_coverage(candidate, sample), 1.0)

    def test_partial_coverage(self):
        candidate = [60]  # only C
        sample = [60, 60, 61, 62]  # C, C, C#, D -> 2/4 covered
        self.assertAlmostEqual(melodic_coverage(candidate, sample), 0.5)

    def test_zero_coverage(self):
        candidate = [61]  # C# only
        sample = [60, 62, 64]  # C, D, E -- none match
        self.assertAlmostEqual(melodic_coverage(candidate, sample), 0.0)

    def test_empty_sample_defined_as_zero_not_error(self):
        self.assertEqual(melodic_coverage([60, 62], []), 0.0)

    def test_octave_invariant(self):
        # A candidate note an octave away from the sample note still covers it
        # (pitch-CLASS coverage, not exact-register coverage -- documented
        # in the module's own docstring).
        self.assertAlmostEqual(melodic_coverage([60], [72, 84, 48]), 1.0)


class TestHarmonicCoverage(unittest.TestCase):
    def test_chord_fully_covered(self):
        candidate = [60, 64, 67]  # C E G
        chords = [[60, 64, 67]]
        self.assertAlmostEqual(harmonic_coverage(candidate, chords), 1.0)

    def test_chord_partially_covered_counts_as_uncovered(self):
        # A chord is only "covered" if ALL tones are playable -- a 2/3
        # match still can't sound the chord correctly on the instrument.
        candidate = [60, 64]  # C E only, missing G
        chords = [[60, 64, 67]]
        self.assertAlmostEqual(harmonic_coverage(candidate, chords), 0.0)

    def test_mixed_chords(self):
        candidate = [60, 64, 67]  # C E G
        chords = [[60, 64, 67], [60, 63, 67]]  # second chord has Eb (63), not covered
        self.assertAlmostEqual(harmonic_coverage(candidate, chords), 0.5)

    def test_no_chords_defined_as_zero_not_error(self):
        self.assertEqual(harmonic_coverage([60, 64, 67], []), 0.0)


class TestRankPitchClasses(unittest.TestCase):
    def test_descending_order(self):
        hist = {pc: 0 for pc in range(12)}
        hist[2] = 10
        hist[0] = 5
        hist[7] = 20
        ranked = rank_pitch_classes_by_frequency(hist)
        self.assertEqual(ranked[0], 7)
        self.assertEqual(ranked[1], 2)
        self.assertEqual(ranked[2], 0)

    def test_ties_broken_by_ascending_pitch_class(self):
        hist = {pc: 1 for pc in range(12)}  # all tied
        ranked = rank_pitch_classes_by_frequency(hist)
        self.assertEqual(ranked, list(range(12)))


class TestTrimToCenter(unittest.TestCase):
    def test_keeps_requested_count(self):
        result = _trim_to_center([1, 2, 3, 4, 5], 3)
        self.assertEqual(len(result), 3)

    def test_no_trim_needed(self):
        result = _trim_to_center([1, 2, 3], 3)
        self.assertEqual(result, [1, 2, 3])

    def test_trims_from_both_ends_not_just_one(self):
        # 7 items down to 3: shouldn't just chop the top 4 or bottom 4
        result = _trim_to_center([1, 2, 3, 4, 5, 6, 7], 3)
        self.assertEqual(len(result), 3)
        self.assertNotEqual(result, [1, 2, 3])
        self.assertNotEqual(result, [5, 6, 7])


class TestBuildOptimizedScale(unittest.TestCase):
    def test_exact_size_returned(self):
        hist = {pc: (12 - pc) for pc in range(12)}  # arbitrary descending weights
        scale = build_optimized_scale(hist, low=60, high=83, size=10)
        self.assertEqual(len(scale), 10)

    def test_prefers_highest_frequency_pitch_classes(self):
        # Only pitch class 0 (C) has any weight -- a 7-note scale in a
        # one-octave-plus register should be dominated by C's if no
        # other class has competing weight and the register allows it.
        hist = {pc: 0 for pc in range(12)}
        hist[0] = 1000
        # Register 60-71 (one octave) has exactly one C (60).
        scale = build_optimized_scale(hist, low=60, high=71, size=1)
        self.assertEqual(scale, [60])

    def test_raises_if_size_exceeds_register(self):
        hist = {pc: 1 for pc in range(12)}
        with self.assertRaises(ValueError):
            build_optimized_scale(hist, low=60, high=65, size=20)  # only 6 notes available

    def test_zero_size_returns_empty(self):
        hist = {pc: 1 for pc in range(12)}
        self.assertEqual(build_optimized_scale(hist, low=60, high=71, size=0), [])

    def test_sorted_ascending(self):
        hist = {pc: (pc % 3) for pc in range(12)}
        scale = build_optimized_scale(hist, low=48, high=95, size=20)
        self.assertEqual(scale, sorted(scale))


class TestExtractChords(unittest.TestCase):
    def test_monophonic_tune_has_no_chords(self):
        tune_notes = [{"midi": 60, "beats": 1}, {"midi": 62, "beats": 1}, {"midi": 64, "beats": 1}]
        self.assertEqual(extract_chords(tune_notes), [])

    def test_simultaneous_notes_form_a_chord(self):
        # Two notes both starting at beat 0 (both listed with the same
        # running cumulative-beat offset at the moment they're added --
        # model it the same way tools/program_reader/roll.py treats
        # "separate entries with the same running position").
        tune_notes = [
            {"midi": 60, "beats": 0},  # zero-duration -> doesn't advance the clock
            {"midi": 64, "beats": 1},  # shares position 0 with the note above, then advances
            {"midi": 67, "beats": 1},  # starts at position 1, alone
        ]
        chords = extract_chords(tune_notes)
        self.assertEqual(len(chords), 1)
        self.assertEqual(sorted(chords[0]), [60, 64])


if __name__ == "__main__":
    unittest.main()
