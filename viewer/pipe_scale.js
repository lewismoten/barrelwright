// pipe_scale.js — browser port of tools/pipe_scale/scale.py's physics.
//
// Same formulas, same comments, same numbers as the Python original —
// this file exists so the live in-browser generator (generator.js) can
// recompute a single pipe's geometry instantly as a builder changes
// inputs, without a server round-trip. The Python CLI
// (tools/pipe_scale/cli.py) remains the batch/offline path for
// generating a full rank at once; this is the interactive single-pipe
// path. Keep the two in sync if the physics ever changes — see
// docs/research/02-pipe-acoustics-and-scaling.md for the derivation.

export const SPEED_OF_SOUND_MM_S = 343000.0; // ~20C, dry air

export function frequencyForMidi(note) {
  // Equal-temperament frequency for a MIDI note number (A4 = 69 = 440Hz).
  return 440.0 * Math.pow(2.0, (note - 69) / 12.0);
}

const NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];

export function midiToName(note) {
  const name = NOTE_NAMES[((note % 12) + 12) % 12];
  const octave = Math.floor(note / 12) - 1;
  return `${name}${octave}`;
}

export function clamp(value, lo, hi) {
  return Math.max(lo, Math.min(hi, value));
}

export function chooseStopBelow(notes, configured) {
  // Default split: lowest ~1/3 of the configured note list is stopped.
  if (configured !== null && configured !== undefined) return configured;
  if (!notes || notes.length === 0) return 0;
  const ordered = [...notes].sort((a, b) => a - b);
  const idx = Math.max(0, Math.floor(ordered.length / 3) - 1);
  return ordered[idx] + 1;
}

export function widthForNote(note, lowestNote, cfg) {
  const semitonesAboveLowest = note - lowestNote;
  const raw =
    cfg.base_width_mm *
    Math.pow(2.0, -semitonesAboveLowest / cfg.halving_interval_semitones);
  return clamp(raw, cfg.min_width_mm, cfg.max_width_mm);
}

export function footBoreForWidth(widthMm) {
  // Minimum feed bore, scaled from pipe width — see scale.py's docstring
  // for the same reasoning (conservative engineering estimate, not a
  // plan-derived value).
  const bore = 2.5 + widthMm * 0.12;
  return clamp(bore, 3.0, 14.0);
}

export function windwayGapForPipe(widthMm, cutupMm) {
  // Windway gap scaled from the pipe's own cut-up — see scale.py's
  // windway_gap_for_pipe docstring (docs/design/08-...md item 2).
  const gap = cutupMm * 0.10;
  return clamp(gap, 0.3, 3.0);
}

/**
 * Compute one pipe's geometry. `cutupOverrideMm`, if given, replaces the
 * stock cutup_fraction-derived cut-up (used by generator.js's lip-material
 * adjustment) and total_length is recomputed from it, matching the
 * `total_length = sounding_length*(1+margin) + cutup + foot + cap` formula
 * in scale.py / docs/research/02-pipe-acoustics-and-scaling.md.
 */
export function computePipe(note, notes, cfg, cutupOverrideMm) {
  const lowest = Math.min(...notes);
  const stopBelow = chooseStopBelow(notes, cfg.stop_below_midi ?? null);
  const stopped = note < stopBelow;

  const freq = frequencyForMidi(note);
  const width = widthForNote(note, lowest, cfg);
  const depth = width; // square cross-section, per the flat-panel design choice

  let soundingLength;
  if (stopped) {
    soundingLength = SPEED_OF_SOUND_MM_S / (4.0 * freq) - 0.3 * width;
  } else {
    soundingLength = SPEED_OF_SOUND_MM_S / (2.0 * freq) - 0.6 * width;
  }
  soundingLength = Math.max(soundingLength, width * 1.5); // geometric floor

  const mouthWidth = width;
  const cutup =
    cutupOverrideMm !== undefined && cutupOverrideMm !== null
      ? cutupOverrideMm
      : mouthWidth * cfg.cutup_fraction;

  const extra = stopped ? cfg.cap_overlap_mm : 0.0;
  const totalLength =
    soundingLength * (1.0 + cfg.voicing_margin) + cutup + cfg.foot_allowance_mm + extra;

  return {
    midi_note: note,
    note_name: midiToName(note),
    frequency_hz: round(freq, 3),
    stopped,
    width_mm: round(width, 2),
    depth_mm: round(depth, 2),
    mouth_width_mm: round(mouthWidth, 2),
    cutup_mm: round(cutup, 2),
    sounding_length_mm: round(soundingLength, 2),
    total_length_mm: round(totalLength, 2),
    foot_bore_mm: round(footBoreForWidth(width), 2),
    cap_or_open: stopped ? "stopped" : "open",
    languid_thickness_mm: cfg.languid_thickness_mm ?? 1.5,
    windway_gap_mm: round(windwayGapForPipe(width, cutup), 2),
  };
}

function round(value, digits) {
  const f = Math.pow(10, digits);
  return Math.round(value * f) / f;
}
