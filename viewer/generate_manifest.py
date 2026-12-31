#!/usr/bin/env python3
"""
generate_manifest.py — scans generated/pipes/*/pipes.json and writes
viewer/manifest.json, the list the dropdown in index.html reads to know
which generated configs exist. Re-run this any time a new config is
generated via tools/pipe_scale/cli.py.

Usage (from viewer/):
    python3 generate_manifest.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIPES_DIR = ROOT / "generated" / "pipes"
CONFIG_DIR = ROOT / "config" / "examples"


def main() -> int:
    entries = []
    for d in sorted(PIPES_DIR.iterdir()):
        pj = d / "pipes.json"
        if not pj.is_file():
            continue
        data = json.loads(pj.read_text())
        # The live in-browser generator (generator.js) needs the *source*
        # organ config (notes list + scale params), not just the computed
        # pipes.json — matched by filename convention (same stem as the
        # generated-output directory name).
        config_json = None
        candidate = CONFIG_DIR / f"{d.name}.json"
        if candidate.is_file():
            config_json = f"../config/examples/{d.name}.json"
        entries.append({
            "id": d.name,
            "label": data.get("organ_name", d.name),
            "pipes_json": f"../generated/pipes/{d.name}/pipes.json",
            "config_json": config_json,
            "pipe_count": data.get("pipe_count"),
        })

    out = Path(__file__).resolve().parent / "manifest.json"
    out.write_text(json.dumps(entries, indent=2) + "\n")
    print(f"Wrote {len(entries)} configs to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
