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
from pipe_scale.svg_export import (
    pipe_panels_svg, pipe_net_svg, windway_shim_svg, hose_collar_svg, EngraveOptions, JointOptions,
)


def body_tier_for_pipe(pipe, materials: dict) -> str:
    """Which material-tier key applies to this pipe's body panels.

    docs/design/03-materials-matrix.md gives pipe body a separate
    treble/bass row (`pipe_body_treble` / `pipe_body_bass`) since bass
    pipes are usually laminated corrugated even when treble pipes are
    thin cereal-box board; stopped pipes are the bass-register ones in
    this generator's convention (see scale.py's stop_below split), so use
    `pipe_body_bass` for stopped pipes and `pipe_body_treble` for open
    ones. Defaults to "trash" (the folded-net layout) if unconfigured.
    """
    key = "pipe_body_bass" if pipe.stopped else "pipe_body_treble"
    return materials.get(key, "trash")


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
    ap.add_argument("--joint-style", choices=["straight", "finger"], default="straight",
                    help="Panel-edge joint style; finger joints are makerspace-tier only")
    ap.add_argument("--no-foot-note", action="store_true", help="Disable the foot Helmholtz note engraving")
    ap.add_argument("--front-flourish", action="store_true", help="Enable the optional front decorative flourish")
    ap.add_argument("--no-back-id", action="store_true", help="Disable the back full-ID engraving")
    ap.add_argument("--no-joint-marks", action="store_true", help="Disable inside-edge joint index marks")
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
    engrave = EngraveOptions(
        foot_note=not args.no_foot_note,
        front_flourish=args.front_flourish,
        back_id=not args.no_back_id,
        joint_marks=not args.no_joint_marks,
    )
    is_makerspace = any(v == "makerspace" for v in cfg.get("materials", {}).values())
    joint_style = args.joint_style if (args.joint_style == "straight" or is_makerspace) else "straight"
    material_thickness = cfg.get("fabrication", {}).get("material_thickness_mm", 3.0)
    joints = JointOptions(style=joint_style, material_thickness_mm=material_thickness, kerf_mm=kerf)

    parts_dir = args.out / "parts"
    parts_dir.mkdir(exist_ok=True)
    materials = cfg.get("materials", {})
    net_count = 0
    for p in rank:
        tier = body_tier_for_pipe(p, materials)
        if tier == "trash":
            svg = pipe_net_svg(p, engrave=engrave)
            net_count += 1
        else:
            svg = pipe_panels_svg(p, kerf_mm=kerf, engrave=engrave, joints=joints)
        (svg_dir / f"{p.midi_note:03d}_{p.note_name}.svg").write_text(svg)
        (parts_dir / f"{p.midi_note:03d}_{p.note_name}_windway_shim.svg").write_text(windway_shim_svg(p))
        (parts_dir / f"{p.midi_note:03d}_{p.note_name}_hose_collar.svg").write_text(hose_collar_svg(p))

    print(f"Wrote {len(rank)} pipes to {args.out}")
    print(f"  pipes.json, cutlist.csv, svg/*.svg ({len(rank)} files), parts/*_windway_shim.svg + *_hose_collar.svg")
    if net_count:
        print(f"  {net_count}/{len(rank)} pipe(s) used the cardboard folded-net layout (trash-tier body material).")
    if joint_style == "finger" and not is_makerspace:
        print("Note: finger joints requested but no part uses the makerspace material tier — falling back to straight cuts.")
    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  - {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
