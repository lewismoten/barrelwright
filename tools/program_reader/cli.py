#!/usr/bin/env python3
"""
cli.py — organ config (+ optional tune) in, roll/spool/box files out.

Usage:
    python3 cli.py test-roll <organ-config.json> --out <dir>
    python3 cli.py tune <organ-config.json> <tune.json> --out <dir>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipe_scale.svg_export import JointOptions
from program_reader.roll import (
    RollConfig, build_test_program, build_tune_program,
    check_track_spacing, check_no_hole_overlaps,
    hole_pattern_svg, punch_guide_svg, program_duration_seconds,
)
from program_reader.spool_box import (
    SpoolBoxConfig, compute_spool, compute_box, check_core_bend_radius,
    label_lines, spool_end_disc_svg, core_wrap_svg, roll_box_svg,
)


def _write_program_outputs(out: Path, program, warnings_extra=None):
    out.mkdir(parents=True, exist_ok=True)
    (out / "hole_pattern.svg").write_text(hole_pattern_svg(program))
    (out / "punch_guide.svg").write_text(punch_guide_svg(program))
    program_json = {
        "title": program.title,
        "roll_width_mm": program.roll_width_mm,
        "roll_length_mm": program.roll_length_mm,
        "notes": program.notes,
        "events": [
            {"position_mm": e.position_mm, "notes": e.notes, "label": e.label, "beats": e.beats}
            for e in program.events
        ],
    }
    (out / "program.json").write_text(json.dumps(program_json, indent=2))
    warnings = check_no_hole_overlaps(program) + (warnings_extra or [])
    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  - {w}")
    print(f"Wrote {out}/hole_pattern.svg, punch_guide.svg, program.json "
          f"({len(program.events)} events, {len(program.holes)} holes, "
          f"roll length {program.roll_length_mm:.1f}mm)")


def _write_spool_box_outputs(out: Path, program, title: str, duration_s, sb_cfg: SpoolBoxConfig):
    out.mkdir(parents=True, exist_ok=True)
    warnings = check_core_bend_radius(
        2.0 * sb_cfg.min_bend_radius_mm * 1.1, sb_cfg.min_bend_radius_mm  # sanity self-check of the helper's own default
    )
    spool = compute_spool(program.roll_length_mm, program.roll_width_mm, sb_cfg)
    box = compute_box(spool, sb_cfg)
    labels = label_lines(title, duration_s, len(program.notes), program.roll_width_mm)

    (out / "spool_end_disc.svg").write_text(spool_end_disc_svg(spool, labels))
    (out / "spool_core_wrap.svg").write_text(core_wrap_svg(spool))
    joint_style = sb_cfg.joint_style if sb_cfg.tier == "makerspace" else "straight"
    joints = JointOptions(style=joint_style, material_thickness_mm=sb_cfg.material_thickness_mm)
    (out / "roll_box.svg").write_text(roll_box_svg(box, labels, joints=joints))

    spec_json = {
        "spool": spool.__dict__,
        "box": box.__dict__,
        "tier": sb_cfg.tier,
        "labels": labels,
    }
    (out / "spool_box_spec.json").write_text(json.dumps(spec_json, indent=2))
    print(f"Wrote {out}/spool_end_disc.svg, spool_core_wrap.svg, roll_box.svg, spool_box_spec.json")
    print(f"  spool: core {spool.core_diameter_mm}mm, wound roll {spool.wound_diameter_mm}mm, "
          f"end disc {spool.end_disc_diameter_mm}mm; box {box.length_mm}x{box.width_mm}x{box.height_mm}mm")
    if warnings:
        for w in warnings:
            print(f"  - {w}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Barrelwright program-reader/roll generator")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_test = sub.add_parser("test-roll", help="Generate the standardized test roll/booklet")
    p_test.add_argument("config", type=Path)
    p_test.add_argument("--out", type=Path, required=True)
    p_test.add_argument("--roll-width-mm", type=float, default=None)
    p_test.add_argument("--hole-diameter-mm", type=float, default=None)
    p_test.add_argument("--tier", choices=["trash", "hardware", "makerspace"], default="trash")
    p_test.add_argument("--box-joint-style", choices=["straight", "finger"], default=None,
                         help="Default: finger at makerspace tier, straight otherwise")

    p_tune = sub.add_parser("tune", help="Generate a roll/spool/box set for a real tune")
    p_tune.add_argument("config", type=Path)
    p_tune.add_argument("tune", type=Path)
    p_tune.add_argument("--out", type=Path, required=True)
    p_tune.add_argument("--roll-width-mm", type=float, default=None)
    p_tune.add_argument("--hole-diameter-mm", type=float, default=None)
    p_tune.add_argument("--tier", choices=["trash", "hardware", "makerspace"], default="trash")
    p_tune.add_argument("--box-joint-style", choices=["straight", "finger"], default=None,
                         help="Default: finger at makerspace tier, straight otherwise")

    args = ap.parse_args()
    cfg = json.loads(args.config.read_text())
    notes = cfg["notes"]

    roll_kwargs = {}
    if args.roll_width_mm is not None:
        roll_kwargs["roll_width_mm"] = args.roll_width_mm
    if args.hole_diameter_mm is not None:
        roll_kwargs["hole_diameter_mm"] = args.hole_diameter_mm
    roll_cfg = RollConfig(**roll_kwargs)

    box_joint_style = args.box_joint_style or ("finger" if args.tier == "makerspace" else "straight")
    sb_cfg = SpoolBoxConfig(tier=args.tier, joint_style=box_joint_style)
    if args.tier == "makerspace":
        sb_cfg.material_thickness_mm = cfg.get("fabrication", {}).get("panel_thickness_mm", 3.0)

    track_warnings = check_track_spacing(notes, roll_cfg)
    if track_warnings:
        print("Track-spacing warnings:", file=sys.stderr)
        for w in track_warnings:
            print(f"  - {w}", file=sys.stderr)

    if args.cmd == "test-roll":
        program = build_test_program(notes, roll_cfg, title=f"{cfg.get('name', 'organ')} test roll")
        _write_program_outputs(args.out, program, warnings_extra=track_warnings)
        _write_spool_box_outputs(args.out, program, program.title, None, sb_cfg)

    elif args.cmd == "tune":
        tune = json.loads(args.tune.read_text())
        program = build_tune_program(notes, tune["notes"], roll_cfg, title=tune["title"])
        _write_program_outputs(args.out, program, warnings_extra=track_warnings)
        duration_s = program_duration_seconds(program, tune.get("tempo_bpm", 100))
        _write_spool_box_outputs(args.out, program, tune["title"], duration_s, sb_cfg)
        print(f"  tune duration: {duration_s:.1f}s at {tune.get('tempo_bpm', 100)} bpm")
        print(f"  source: {tune.get('source', '(none recorded)')}")
        print(f"  license: {tune.get('license', '(none recorded)')}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
