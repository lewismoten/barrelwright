#!/usr/bin/env python3
"""
cli.py — pipes.json in, case footprint + cuttable panel SVGs out.

Usage:
    python3 cli.py <pipes.json> --out <output-dir> --tier trash|hardware|makerspace
    python3 cli.py <pipes.json> --out <output-dir> --tier makerspace --motor-mount
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # allow `from case_layout import ...`

from case_layout.layout import compute_case_footprint, PressureBoxBay
from case_layout.svg_export import panel_svg, corner_joint_marks_svg, motor_mount_note_svg, _case_joint_options_for_tier


def main() -> int:
    ap = argparse.ArgumentParser(description="Barrelwright case/panel/base layout generator")
    ap.add_argument("pipes_json", type=Path, help="Path to a pipe_scale-generated pipes.json")
    ap.add_argument("--out", type=Path, required=True, help="Output directory")
    ap.add_argument("--tier", choices=["trash", "hardware", "makerspace"], default="hardware")
    ap.add_argument("--kerf", type=float, default=0.0, help="Laser kerf (mm), makerspace tier only")
    ap.add_argument("--motor-mount", action="store_true",
                    help="Also generate the OPTIONAL motor-mount plate (docs/design/02-build-stages.md stage 15)")
    ap.add_argument("--pressure-box-w", type=float, default=150.0)
    ap.add_argument("--pressure-box-d", type=float, default=120.0)
    ap.add_argument("--pressure-box-h", type=float, default=80.0)
    args = ap.parse_args()

    pipes_json = json.loads(args.pipes_json.read_text())
    pbox = PressureBoxBay(width_mm=args.pressure_box_w, depth_mm=args.pressure_box_d,
                           height_mm=args.pressure_box_h)
    case = compute_case_footprint(pipes_json, tier=args.tier, pressure_box=pbox,
                                   include_motor_mount=args.motor_mount)

    args.out.mkdir(parents=True, exist_ok=True)

    footprint_out = {
        "tier": case.tier,
        "case_width_mm": case.case_width_mm,
        "case_depth_mm": case.case_depth_mm,
        "case_height_mm": case.case_height_mm,
        "pipe_bay": {
            "total_width_mm": case.bay.total_width_mm,
            "max_depth_mm": case.bay.max_depth_mm,
            "max_height_mm": case.bay.max_height_mm,
            "height_step_mm": case.bay.height_step_mm,
            "regions": [
                {"stopped": r.stopped, "pipe_names": r.pipe_names, "width_mm": r.width_mm,
                 "depth_mm": r.depth_mm, "height_mm": r.height_mm}
                for r in case.bay.regions
            ],
        },
        "pressure_box_bay": {
            "width_mm": case.pressure_box.width_mm, "depth_mm": case.pressure_box.depth_mm,
            "height_mm": case.pressure_box.height_mm,
            "is_placeholder": case.pressure_box.is_placeholder,
            "note": "Placeholder — the pressure-box generator doesn't exist yet, see docs/progress.md",
        },
        "panels": [
            {"name": p.name, "width_mm": p.width_mm, "height_mm": p.height_mm,
             "thickness_mm": p.thickness_mm, "needs_brace": p.needs_brace, "brace_reason": p.brace_reason}
            for p in case.panels
        ],
        "motor_mount": None if case.motor_mount is None else {
            "name": case.motor_mount.name, "width_mm": case.motor_mount.width_mm,
            "height_mm": case.motor_mount.height_mm, "thickness_mm": case.motor_mount.thickness_mm,
        },
    }
    (args.out / "case_footprint.json").write_text(json.dumps(footprint_out, indent=2))

    svg_dir = args.out / "svg"
    svg_dir.mkdir(exist_ok=True)
    for p in case.panels:
        svg = panel_svg(p, tier=args.tier, kerf_mm=args.kerf)
        (svg_dir / f"{p.name}.svg").write_text(svg)

    joints = _case_joint_options_for_tier(args.tier, case.panels[0].thickness_mm, args.kerf)
    (svg_dir / "corner_joint_marks.svg").write_text(corner_joint_marks_svg(case, joints))

    if case.motor_mount is not None:
        (svg_dir / "motor_mount_plate_OPTIONAL.svg").write_text(motor_mount_note_svg(case.motor_mount))

    print(f"Wrote case footprint ({case.case_width_mm}x{case.case_depth_mm}x{case.case_height_mm}mm, "
          f"{args.tier} tier) to {args.out}")
    print(f"  case_footprint.json, svg/*.svg ({len(list(svg_dir.glob('*.svg')))} files)")
    braced = [p.name for p in case.panels if p.needs_brace]
    if braced:
        print(f"Panels needing a center brace at this tier/size: {', '.join(braced)}")
    if case.bay.height_step_mm > 0:
        print(f"Pipe bay has a stopped/open height step of {case.bay.height_step_mm}mm "
              f"(see docs/progress.md's Known open questions).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
