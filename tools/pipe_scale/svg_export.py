"""
svg_export.py — turns a PipeSpec into cuttable flat-panel SVGs.

Four side panels (front/back/left/right) form a rectangular tube; a foot
block closes the bottom with the windway gap and mouth cut into the front
panel; stopped pipes get an extra cap panel. This is a flat-panel, no-taper,
no-miter design (see docs/research/01-history-and-precedents.md and
02-build-stages.md) chosen specifically so every part here can be cut from
flat sheet stock with scissors, a laser, or a vinyl cutter — nothing here is
copied from any plan set, it's a direct geometric consequence of the pipe
dimensions in scale.py.

Units: millimeters. SVG user units are set 1:1 to mm via a viewBox.
"""
from __future__ import annotations

from .scale import PipeSpec


def _svg_header(width_mm: float, height_mm: float) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width_mm}mm" height="{height_mm}mm" '
        f'viewBox="0 0 {width_mm} {height_mm}">\n'
    )


def _rect(x, y, w, h, stroke="red", fill="none", stroke_width=0.1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" ' \
           f'fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>\n'


def _line(x1, y1, x2, y2, stroke="blue", stroke_width=0.1, dash=None):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" ' \
           f'stroke="{stroke}" stroke-width="{stroke_width}"{dash_attr}/>\n'


def _text(x, y, s, size=3):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-family="sans-serif">{s}</text>\n'


def pipe_panels_svg(pipe: PipeSpec, kerf_mm: float = 0.0) -> str:
    """
    One SVG containing all flat panels for a single pipe, laid out side by
    side: front (with mouth cutline + windway gap marker), back, left side,
    right side, foot block outline, and — for stopped pipes — the cap.
    Laser-cut lines are RED (cut), engrave/fold reference lines are BLUE
    dashed. kerf_mm is added to every outer dimension so a laser builder can
    compensate; leave at 0 for a print-and-cut-by-hand template.
    """
    w = pipe.width_mm + kerf_mm
    d = pipe.depth_mm + kerf_mm
    body_h = pipe.total_length_mm - pipe.foot_bore_mm  # body above the foot block
    foot_h = pipe.foot_bore_mm + 10  # foot block height, a little taller than the bore for gluing margin
    gap = 10  # spacing between panels on the sheet

    panels = [
        ("front", w, body_h),
        ("back", w, body_h),
        ("left", d, body_h),
        ("right", d, body_h),
        ("foot", w, foot_h),
    ]
    if pipe.stopped:
        panels.append(("cap", w + 4, d + 4))

    total_width = sum(p[1] for p in panels) + gap * (len(panels) - 1)
    total_height = max(p[2] for p in panels) + 20  # label margin

    svg = [_svg_header(total_width, total_height)]
    x_cursor = 0.0
    for name, pw, ph in panels:
        svg.append(_rect(x_cursor, 10, pw, ph))
        svg.append(_text(x_cursor, 7, f"{pipe.note_name} ({pipe.midi_note}) — {name}"))

        if name == "front":
            # mouth cut-up line and windway gap marker
            mouth_y = 10 + ph - pipe.cutup_mm
            svg.append(_line(x_cursor, mouth_y, x_cursor + pw, mouth_y, stroke="blue", dash="2,1"))
            svg.append(_text(x_cursor + 1, mouth_y - 1, f"cut-up {pipe.cutup_mm}mm", size=2.2))
            windway_y = 10 + ph - 2
            svg.append(_line(x_cursor, windway_y, x_cursor + pw, windway_y, stroke="green", dash="1,1"))
            svg.append(_text(x_cursor + 1, windway_y + 4, "windway gap — set with shim, see jigs/tuning-jig.md", size=1.8))

        if name == "foot":
            bore_x = x_cursor + pw / 2 - pipe.foot_bore_mm / 2
            svg.append(_rect(bore_x, 10 + ph - pipe.foot_bore_mm - 2, pipe.foot_bore_mm, pipe.foot_bore_mm, stroke="orange"))
            svg.append(_text(x_cursor + 1, 10 + ph - pipe.foot_bore_mm - 4, f"feed bore {pipe.foot_bore_mm}mm", size=2.2))

        x_cursor += pw + gap

    svg.append("</svg>\n")
    return "".join(svg)
