#!/usr/bin/env python3
"""
cli.py — config in, cut list + pipes.json + per-pipe SVGs out.

Usage:
    python3 cli.py <config.json> --out <output-dir>
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # allow `from pipe_scale import ...`

from pipe_scale.scale import ScaleConfig, compute_rank, rank_to_dicts, check_monotonic_cutup
from pipe_scale.svg_export import pipe_panels_svg


def validate_config(cfg: dict) -> list[str]:
    errors = []
    if "notes" not in cfg or not cfg["notes"]:
        errors.append("config.notes must be a non-empty list of MIDI note numbers")
        return errors
    notes = cfg["notes"]
    if len(set(notes)) != len(notes):
        errors.append("config.notes contains duplicate note numbers")
    if "scale" not in cfg:
        errors.append("config.scale is required")
        return errors
    s = cfg["scale"]
    min_w = s.get("min_width_mm", 10)
    max_w = s.get("max_width_mm", 70)
    if min_w >= max_w:
        errors.append(f"scale.min_width_mm ({min_w}) must be less than scale.max_width_mm ({max_w})")
    if s.get("base_width_mm", 0) <= 0:
        errors.append("scale.base_width_mm must be > 0")
    if s.get("halving_interval_semitones", 0) <= 0:
        errors.append("scale.halving_interval_semitones must be > 0")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description="Barrelwright pipe-scale generator")
    ap.add_argument("config", type=Path, help="Path to an organ-config JSON file")
    ap.add_argument("--out", type=Path, required=True, help="Output directory")
    ap.add_argument("--kerf", type=float, default=None, help="Override laser kerf (mm), default from config.fabrication")
    args = ap.parse_args()

    cfg = json.loads(args.config.read_text())
    errors = validate_config(cfg)
    if errors:
        print("Config validation failed:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    scale_cfg = ScaleConfig.from_dict(cfg["scale"])
    rank = compute_rank(cfg["notes"], scale_cfg)

    warnings = check_monotonic_cutup(rank)

    kerf = args.kerf
    if kerf is None:
        kerf = cfg.get("fabrication", {}).get("laser_kerf_mm", 0.0) \
            if any(v == "makerspace" for v in cfg.get("materials", {}).values()) else 0.0

    args.out.mkdir(parents=True, exist_ok=True)

    # pipes.json
    pipes_json = {
        "organ_name": cfg.get("name", "unnamed"),
        "wind": cfg.get("wind", {}),
        "pipe_count": len(rank),
        "pipes": rank_to_dicts(rank),
        "warnings": warnings,
    }
    (args.out / "pipes.json").write_text(json.dumps(pipes_json, indent=2))

    # cutlist.csv
    with (args.out / "cutlist.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "midi_note", "note_name", "frequency_hz", "type", "width_mm", "depth_mm",
            "mouth_width_mm", "cutup_mm", "sounding_length_mm", "total_length_mm", "foot_bore_mm",
        ])
        for p in rank:
            writer.writerow([
                p.midi_note, p.note_name, p.frequency_hz, p.cap_or_open, p.width_mm, p.depth_mm,
                p.mouth_width_mm, p.cutup_mm, p.sounding_length_mm, p.total_length_mm, p.foot_bore_mm,
            ])

    # per-pipe SVGs
    svg_dir = args.out / "svg"
    svg_dir.mkdir(exist_ok=True)
    for p in rank:
        svg = pipe_panels_svg(p, kerf_mm=kerf)
        (svg_dir / f"{p.midi_note:03d}_{p.note_name}.svg").write_text(svg)

    print(f"Wrote {len(rank)} pipes to {args.out}")
    print(f"  pipes.json, cutlist.csv, svg/*.svg ({len(rank)} files)")
    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  - {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
