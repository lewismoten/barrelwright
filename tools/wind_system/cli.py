#!/usr/bin/env python3
"""
cli.py — wind-system sizing report + cut-file generator.

Usage:
    python3 cli.py <config.json> --out <output-dir> \\
        [--bellows-material trash|hardware|makerspace] \\
        [--reservoir-material trash|hardware|makerspace] \\
        [--pressure-box-material trash|hardware|makerspace] \\
        [--crank-rpm 60] [--feeder-count 2]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # allow `from pipe_scale import ...`

from pipe_scale.scale import ScaleConfig, compute_rank  # noqa: E402
from wind_system.sizing import compute_wind_sizing, DEFAULT_CRANK_RPM, DEFAULT_FEEDER_COUNT  # noqa: E402
from wind_system.svg_export import (  # noqa: E402
    bellows_layout, bellows_svg, reservoir_layout, reservoir_svg,
    pressure_box_layout, pressure_box_svg,
)


def main() -> int:
    ap = argparse.ArgumentParser(description="Barrelwright wind-system sizing + cut-file generator")
    ap.add_argument("config", type=Path, help="Path to an organ-config JSON file")
    ap.add_argument("--out", type=Path, required=True, help="Output directory")
    ap.add_argument("--bellows-material", choices=["trash", "hardware", "makerspace"], default="trash")
    ap.add_argument("--reservoir-material", choices=["trash", "hardware", "makerspace"], default="trash")
    ap.add_argument("--pressure-box-material", choices=["trash", "hardware", "makerspace"], default="trash")
    ap.add_argument("--crank-rpm", type=float, default=DEFAULT_CRANK_RPM)
    ap.add_argument("--feeder-count", type=int, default=DEFAULT_FEEDER_COUNT)
    args = ap.parse_args()

    cfg = json.loads(args.config.read_text())
    if "notes" not in cfg or "scale" not in cfg:
        print("Config must have 'notes' and 'scale' (see config/examples/*.json)", file=sys.stderr)
        return 1

    report = compute_wind_sizing(cfg, crank_rpm=args.crank_rpm, feeder_count=args.feeder_count)

    args.out.mkdir(parents=True, exist_ok=True)

    # wind_sizing.json — the "show your work" sizing report
    report_dict = {
        "organ_name": cfg.get("name", "unnamed"),
        "pressure_mm_wc": report.pressure_mm_wc,
        "max_simultaneous_notes": report.max_simultaneous_notes,
        "pipe_count": report.pipe_count,
        "worst_case_chord_pipe_count": report.chord_pipe_count,
        "worst_case_chord_midi_notes": report.chord_notes,
        "per_pipe_flow_lpm": report.per_pipe_flow_lpm,
        "total_chord_flow_m3_s": report.total_chord_flow_m3_s,
        "total_chord_flow_lpm": round(report.total_chord_flow_lpm, 2),
        "bellows": {
            "crank_rpm": report.bellows.crank_rpm,
            "feeder_count": report.bellows.feeder_count,
            "stroke_period_s": round(report.bellows.stroke_period_s, 4),
            "margin": report.bellows.margin,
            "displacement_per_stroke_liters": round(report.bellows.displacement_per_stroke_liters, 3),
        },
        "reservoir": {
            "crank_rpm": report.reservoir.crank_rpm,
            "feeder_count": report.reservoir.feeder_count,
            "gap_seconds": round(report.reservoir.gap_seconds, 4),
            "margin": report.reservoir.margin,
            "buffer_volume_liters": round(report.reservoir.buffer_volume_liters, 3),
        },
        "resonance_hz_at_working_height": round(report.resonance_hz_at_working_height, 2),
        "warnings": report.warnings,
    }
    (args.out / "wind_sizing.json").write_text(json.dumps(report_dict, indent=2))

    # Bellows cut file
    b_layout = bellows_layout(report.bellows, material_tier=args.bellows_material)
    (args.out / "bellows.svg").write_text(bellows_svg(b_layout))

    # Reservoir cut file
    r_layout = reservoir_layout(report.reservoir, material_tier=args.reservoir_material,
                                 pressure_mm_wc=report.pressure_mm_wc)
    (args.out / "reservoir.svg").write_text(reservoir_svg(r_layout))

    # Pressure box cut file — sized from the actual pipe rank
    scale_cfg = ScaleConfig.from_dict(cfg["scale"])
    rank = compute_rank(cfg["notes"], scale_cfg)
    pb_layout = pressure_box_layout(rank, material_tier=args.pressure_box_material)
    (args.out / "pressure_box.svg").write_text(pressure_box_svg(pb_layout))

    print(f"Wrote wind_sizing.json, bellows.svg, reservoir.svg, pressure_box.svg to {args.out}")
    print(f"  Worst-case chord: {report.chord_pipe_count}/{report.pipe_count} pipes, "
          f"{report.total_chord_flow_lpm:.1f} L/min total at {report.pressure_mm_wc}mm w.c.")
    print(f"  Bellows: {b_layout.board_width_mm}x{b_layout.board_length_mm}mm boards, "
          f"{b_layout.displacement_per_stroke_liters:.2f} L/stroke ({args.bellows_material} tier)")
    print(f"  Reservoir: {r_layout.length_mm}x{r_layout.width_mm}x{r_layout.working_height_mm}mm, "
          f"{r_layout.buffer_volume_liters:.2f} L buffer, ~{r_layout.weight_kg}kg weighted-top trim "
          f"({args.reservoir_material} tier)")
    print(f"  Pressure box: {pb_layout.length_mm}x{pb_layout.depth_mm}x{pb_layout.height_mm}mm, "
          f"{len(pb_layout.feed_holes)} feed holes ({args.pressure_box_material} tier)")
    if report.warnings:
        print("Warnings:")
        for w in report.warnings:
            print(f"  - {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
