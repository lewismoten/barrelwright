#!/usr/bin/env python3
"""
cli.py — drivetrain config in, sizing report (JSON) + cut-file SVGs out.

Usage:
    python3 cli.py [--config drivetrain-config.json] --out <output-dir>

A config JSON is optional; any field omitted falls back to
DrivetrainConfig's documented defaults (see sizing.py and
docs/research/06-crank-drivetrain-and-speed-regulation.md for where each
default comes from).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # allow `from drivetrain import ...`

from drivetrain.sizing import DrivetrainConfig, compute_drivetrain, spec_to_dict
from drivetrain.svg_export import drive_disc_svg, crank_handle_svg


def main() -> int:
    ap = argparse.ArgumentParser(description="Barrelwright drivetrain sizing + cut-file generator")
    ap.add_argument("--config", type=Path, default=None, help="Optional drivetrain config JSON")
    ap.add_argument("--out", type=Path, required=True, help="Output directory")
    ap.add_argument("--tier", choices=["trash", "hardware", "makerspace"], default=None,
                     help="Generate cut files for only this material tier (default: all three)")
    args = ap.parse_args()

    cfg_dict = json.loads(args.config.read_text()) if args.config else {}
    cfg = DrivetrainConfig.from_dict(cfg_dict)
    spec = compute_drivetrain(cfg)

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "drivetrain.json").write_text(json.dumps({
        "config": cfg.__dict__,
        "spec": spec_to_dict(spec),
    }, indent=2))

    svg_dir = args.out / "svg"
    svg_dir.mkdir(exist_ok=True)

    tiers = [args.tier] if args.tier else ["trash", "hardware", "makerspace"]
    flywheel_radius_mm = cfg.flywheel_radius_m * 1000.0
    for tier in tiers:
        (svg_dir / f"drive_disc_{tier}.svg").write_text(drive_disc_svg(spec, flywheel_radius_mm, tier))
        (svg_dir / f"crank_handle_{tier}.svg").write_text(crank_handle_svg(tier))

    print(f"Wrote drivetrain.json and {len(tiers) * 2} SVG(s) to {args.out}")
    print(f"  mean crank {spec.crank_rpm_mean} rpm -> flywheel inertia "
          f"{spec.required_flywheel_inertia_kg_m2} kg*m^2 -> {cfg.flywheel_style} mass "
          f"{spec.flywheel_mass_kg} kg at r={flywheel_radius_mm}mm")
    print(f"  crankshaft diameter >= {spec.crankshaft_diameter_mm} mm "
          f"(SF={cfg.crank_safety_factor}, allow_shear={cfg.crank_material_allow_shear_pa/1e6}MPa)")
    print(f"  gear/pulley ratio {spec.gear_ratio}:1 -> barrel {cfg.barrel_target_rpm} rpm "
          f"(worm wheel {spec.worm_wheel_teeth} teeth @ {cfg.worm_starts} start(s))")
    print(f"  clutch: {spec.clutch_required_normal_force_n} N normal force -> "
          f"{spec.clutch_torque_capacity_nm} N*m capacity")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
