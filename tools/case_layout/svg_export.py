"""
svg_export.py — turns a CaseFootprint into cuttable flat-panel SVGs.

Reuses the straight-vs-finger-joint geometry and engraved-index-mark
approach already built for pipes in tools/pipe_scale/svg_export.py (per the
task brief: "consistent builder experience across every part of the kit"),
rather than re-deriving finger-joint math from scratch. Engrave/cut color
convention matches that module too: red solid = cut, blue/green dashed =
engrave/reference, brown = joint index letters.

Tier-specific joint styles per docs/design/03-materials-matrix.md's
"Base/case panels" row:
  - trash:      glued straight (butt) corner joints (cardboard/foamboard)
  - hardware:   butt-jointed, screwed (straight cut + screw pilot marks)
  - makerspace: laser-cut finger joints at every case-panel corner
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # allow `from pipe_scale import ...`

from pipe_scale.svg_export import (  # noqa: E402 — reuse, not reinvent (see module docstring)
    _svg_header, _rect, _line, _text, _polyline,
    finger_count_for_edge, finger_edge_path, JointOptions,
)
from case_layout.layout import CaseFootprint, PanelSpec  # noqa: E402


CASE_JOINT_LETTERS = ["E", "F", "G", "H"]  # case corners, distinct from pipe joints' A-D


def _case_joint_options_for_tier(tier: str, thickness_mm: float, kerf_mm: float) -> JointOptions:
    style = "finger" if tier == "makerspace" else "straight"
    return JointOptions(style=style, material_thickness_mm=thickness_mm, kerf_mm=kerf_mm)


def _screw_pilot_marks(x: float, y: float, w: float, h: float, inset: float = 15.0) -> str:
    """Hardware-tier corner screw-pilot marks (small orange circles), since
    that tier is butt-jointed and screwed rather than glued or finger-
    jointed. Purely a marking layer — does not change the cut outline."""
    out = []
    for cx, cy in [(x + inset, y + inset), (x + w - inset, y + inset),
                   (x + inset, y + h - inset), (x + w - inset, y + h - inset)]:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="1.5" fill="none" stroke="orange" stroke-width="0.1"/>\n')
    return "".join(out)


def _finger_edge_outline(x: float, y: float, w: float, h: float, joints: JointOptions) -> str:
    """Panel outline with finger-jointed left/right edges (the edges that
    meet the adjacent case panel at a corner) — same tab-depth convention as
    pipe_scale.svg_export._finger_panel_outline, reused rather than
    reimplemented."""
    segs = finger_edge_path(h, joints, start_with_tab=True)
    depth = joints.material_thickness_mm * 0.6
    pts_left = [(x, y)]
    cy = y
    for seg, is_tab in segs:
        cx = x if is_tab else x + depth
        pts_left.append((cx, cy))
        cy += seg
        pts_left.append((cx, cy))
    pts_left.append((x, y + h))
    full = [(x + w, y)] + pts_left[1:] + [(x + w, y + h), (x + w, y)]
    return _polyline(full, stroke="red", dash=None)


def panel_svg(panel: PanelSpec, tier: str, kerf_mm: float = 0.0,
              label_extra: str = "") -> str:
    """One SVG for a single case panel (base/side/front/back/lid/motor
    mount). w/h are the panel's own plan dimensions; joint style/marking is
    tier-driven per docs/design/03-materials-matrix.md."""
    w = panel.width_mm + kerf_mm
    h = panel.height_mm + kerf_mm
    margin = 20.0
    total_w, total_h = w + margin, h + margin
    joints = _case_joint_options_for_tier(tier, panel.thickness_mm, kerf_mm)

    svg = [_svg_header(total_w, total_h)]
    x, y = margin / 2, margin / 2

    if joints.style == "finger":
        svg.append(_finger_edge_outline(x, y, w, h, joints))
        svg.append(_line(x, y, x + w, y, stroke="red"))
        svg.append(_line(x, y + h, x + w, y + h, stroke="red"))
    else:
        svg.append(_rect(x, y, w, h))
        if tier == "hardware":
            svg.append(_screw_pilot_marks(x, y, w, h))

    svg.append(_text(x, y - 3, f"{panel.name} — {w:.0f}mm x {h:.0f}mm, {panel.thickness_mm:.1f}mm stock"))
    if label_extra:
        svg.append(_text(x, total_h - 2, label_extra, size=2.2))

    if panel.needs_brace:
        mid = x + w / 2
        svg.append(_line(mid, y, mid, y + h, stroke="green", dash="2,1"))
        svg.append(_text(mid + 1, y + h / 2, "CENTER BRACE REQUIRED — " + panel.brace_reason,
                          size=2.0, stroke="darkgreen"))

    svg.append(_text(2, total_h - 2, f"Joint style: {joints.style}, tier: {tier}", size=1.8))
    svg.append("</svg>\n")
    return "".join(svg)


def corner_joint_marks_svg(footprint: CaseFootprint, joints: JointOptions) -> str:
    """A small standalone reference sheet of the case's corner index marks
    (E/F/G/H, per CASE_JOINT_LETTERS above, distinct from the pipe panels'
    A-D letters) — same inside-edge index-letter convention as
    tools/pipe_scale/svg_export.py's pipe joints, applied to the four
    base-to-wall corners so a builder matches panels consistently."""
    svg = [_svg_header(80, 40)]
    svg.append(_text(2, 6, "Case corner index marks (mirror when engraving on the inside face):", size=2.2))
    for i, letter in enumerate(CASE_JOINT_LETTERS):
        svg.append(_text(5 + i * 18, 20, letter, size=6, stroke="brown"))
        svg.append(_text(5 + i * 18, 28, ["base-left", "left-front", "front-right", "right-base"][i], size=1.8))
    svg.append("</svg>\n")
    return "".join(svg)


def motor_mount_note_svg(panel: PanelSpec) -> str:
    """The optional motor-mount plate, emitted as a clearly-labeled-optional
    separate file — per docs/design/00-overview-and-goals.md's non-goals
    framing (additive, never required) and docs/design/02-build-stages.md
    stage 15. Generic bolt-pattern footprint only; a builder drills the
    actual bolt holes against their specific motor, per
    docs/design/03-materials-matrix.md's "Motor mount (optional)" row."""
    w, h = panel.width_mm, panel.height_mm
    margin = 20.0
    svg = [_svg_header(w + margin, h + margin)]
    x, y = margin / 2, margin / 2
    svg.append(_rect(x, y, w, h))
    svg.append(_text(x, y - 3, "OPTIONAL — motor mount plate (electric motor in place of hand crank)"))
    svg.append(_text(x, y + h + 6,
                      "Drill bolt pattern to match your actual gear motor before cutting final holes.",
                      size=2.0))
    svg.append("</svg>\n")
    return "".join(svg)
