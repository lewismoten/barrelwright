"""
svg_export.py — drive-disc/pulley and crank-handle cut files, per material
tier, per docs/design/03-materials-matrix.md's pattern.

Tiers (matching the existing materials-matrix row for "Pulleys/drive
discs" and "Crank handle"):
  - trash: a weighted, repurposed bicycle-wheel-rim-style disc profile
    (scavenged CD/lid hub + rim-weighting guide, see
    docs/design/10-drivetrain-generator.md) and a drilled dowel/spoon-handle
    crank profile.
  - hardware: a hardware-store pulley profile (V-groove hint) sized to the
    computed diameter, and a cabinet-knob-on-rod crank profile.
  - makerspace: a laser-cut plywood disc (with a spoke-relief pattern to
    push mass to the rim, matching the rim/hoop sizing math) or a
    3D-printed hub profile, and a 3D-printed ergonomic handle profile.

These are flat 2D profile/footprint SVGs (outline, laser/print-cut
convention shared with tools/pipe_scale/svg_export.py: red = cut line,
green/blue dashed = engrave/reference), not 3D models — same explicitly
documented limitation as tools/pipe_scale's hose-collar SVG.
"""
from __future__ import annotations

import math

from .sizing import DrivetrainSpec


def _svg_header(width_mm: float, height_mm: float) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width_mm}mm" height="{height_mm}mm" '
        f'viewBox="0 0 {width_mm} {height_mm}">\n'
    )


def _circle(cx, cy, r, stroke="red", fill="none", stroke_width=0.2, dash=None):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{stroke_width}"{dash_attr}/>\n')


def _line(x1, y1, x2, y2, stroke="blue", stroke_width=0.2, dash=None):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{stroke}" stroke-width="{stroke_width}"{dash_attr}/>\n')


def _rect(x, y, w, h, stroke="red", fill="none", stroke_width=0.2):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>\n')


def _text(x, y, s, size=3, fill="black", anchor=None):
    anchor_attr = f' text-anchor="{anchor}"' if anchor else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-family="sans-serif" '
            f'fill="{fill}"{anchor_attr}>{s}</text>\n')


def _stroboscope_mark(cx, cy, r):
    """A single radial tick at 12 o'clock on the disc rim — the one mark
    the build-stage RPM-verification jig needs (see
    docs/design/10-drivetrain-generator.md's test/jig section and
    docs/research/06-...md's stroboscope citations). Drawn on every tier so
    no part needs modification later to add it."""
    return (
        _line(cx, cy - r, cx, cy - r * 0.82, stroke="black", stroke_width=0.6)
        + _text(cx + 2, cy - r * 0.78, "RPM mark", size=2.2, fill="black")
    )


def drive_disc_svg(spec: DrivetrainSpec, radius_mm: float, tier: str, hub_bore_mm: float = 8.0) -> str:
    """Drive disc / flywheel profile. radius_mm should come from the
    DrivetrainConfig's flywheel_radius_m (converted to mm) for the flywheel
    itself, or from a computed pulley diameter for a reduction pulley —
    caller picks which radius this particular disc needs."""
    if tier not in ("trash", "hardware", "makerspace"):
        raise ValueError("tier must be trash, hardware, or makerspace")

    pad = 10.0
    size = 2 * radius_mm + 2 * pad
    cx = cy = radius_mm + pad

    svg = [_svg_header(size, size)]
    svg.append(_circle(cx, cy, radius_mm, stroke="red"))
    svg.append(_circle(cx, cy, hub_bore_mm / 2.0, stroke="red"))
    svg.append(_text(cx, pad - 2, f"drive disc — {tier} tier — r={radius_mm}mm", anchor="middle", size=3))
    svg.append(_stroboscope_mark(cx, cy, radius_mm))

    if tier == "trash":
        # Weighted bicycle-wheel-rim-style disc: an outer rim-weighting
        # guide ring (glue washers/repurposed rim strip here to push mass
        # to the rim, per the rim/hoop inertia math — m = I/r^2, half the
        # mass of a solid disc for the same inertia) plus spoke holes to
        # reduce scavenged-material weight everywhere else.
        rim_guide_r = radius_mm * 0.88
        svg.append(_circle(cx, cy, rim_guide_r, stroke="green", dash="2,1"))
        svg.append(_text(cx, cy + rim_guide_r + 4, "glue washers/weights along this ring (rim-weighted flywheel)",
                          anchor="middle", size=2.2, fill="darkgreen"))
        spoke_r = radius_mm * 0.45
        for i in range(4):
            a = i * math.pi / 2.0
            svg.append(_circle(cx + spoke_r * math.cos(a), cy + spoke_r * math.sin(a), radius_mm * 0.08,
                                stroke="blue", dash="1,1"))
        svg.append(_text(cx, cy + 4, "scavenged CD/lid/coffee-can-lid blank", anchor="middle", size=2.2))
    elif tier == "hardware":
        groove_r = radius_mm * 0.92
        svg.append(_circle(cx, cy, groove_r, stroke="blue", dash="1.5,1"))
        svg.append(_text(cx, cy + groove_r + 4, "V-groove for hardware-store pulley stock", anchor="middle", size=2.2))
    else:  # makerspace
        # Spoke-relief pattern: cut material out of the middle, leaving
        # mass concentrated near the rim — the laser-cut realization of
        # the same rim/hoop-inertia strategy as the trash tier's weighted
        # ring, but achieved by removing material instead of adding it.
        inner_r = radius_mm * 0.35
        outer_spoke_r = radius_mm * 0.80
        svg.append(_circle(cx, cy, inner_r, stroke="red"))
        n_spokes = 5
        spoke_w = radius_mm * 0.07
        for i in range(n_spokes):
            a = i * 2 * math.pi / n_spokes
            x0 = cx + inner_r * math.cos(a) - spoke_w * math.sin(a)
            y0 = cy + inner_r * math.sin(a) + spoke_w * math.cos(a)
            x1 = cx + inner_r * math.cos(a) + spoke_w * math.sin(a)
            y1 = cy + inner_r * math.sin(a) - spoke_w * math.cos(a)
            x2 = cx + outer_spoke_r * math.cos(a) + spoke_w * math.sin(a)
            y2 = cy + outer_spoke_r * math.sin(a) - spoke_w * math.cos(a)
            x3 = cx + outer_spoke_r * math.cos(a) - spoke_w * math.sin(a)
            y3 = cy + outer_spoke_r * math.sin(a) + spoke_w * math.cos(a)
            svg.append(f'<polygon points="{x0},{y0} {x1},{y1} {x2},{y2} {x3},{y3}" '
                        f'fill="none" stroke="red" stroke-width="0.2"/>\n')
        svg.append(_text(cx, cy + 4, "laser-cut plywood disc, rim-weighted by relief pattern",
                          anchor="middle", size=2.0))

    svg.append("</svg>\n")
    return "".join(svg)


def crank_handle_svg(tier: str, grip_length_mm: float = 80.0, shaft_diameter_mm: float = 8.0) -> str:
    """Crank handle profile — a bent offset arm with a free-spinning grip,
    per docs/design/03-materials-matrix.md's crank-handle row."""
    if tier not in ("trash", "hardware", "makerspace"):
        raise ValueError("tier must be trash, hardware, or makerspace")

    throw_mm = max(grip_length_mm * 0.6, 30.0)  # crank throw (offset radius)
    pad = 10.0
    width = throw_mm + grip_length_mm + 3 * pad
    height = grip_length_mm * 0.6 + 2 * pad

    hub_x, hub_y = pad, height / 2.0
    grip_x, grip_y = hub_x + throw_mm, height / 2.0

    svg = [_svg_header(width, height)]
    svg.append(_text(width / 2.0, pad - 3, f"crank handle — {tier} tier", anchor="middle", size=3))
    svg.append(_line(hub_x, hub_y, grip_x, grip_y, stroke="red", stroke_width=shaft_diameter_mm * 0.3))
    svg.append(_circle(hub_x, hub_y, shaft_diameter_mm / 2.0, stroke="red"))
    svg.append(_circle(grip_x, grip_y, shaft_diameter_mm / 2.0, stroke="red"))
    svg.append(_text(hub_x, hub_y - shaft_diameter_mm - 2, "crankshaft hub", anchor="middle", size=2.2))

    if tier == "trash":
        svg.append(_rect(grip_x - 6, grip_y - grip_length_mm / 2.0, 12, grip_length_mm, stroke="blue", stroke_width=0.2))
        svg.append(_text(grip_x, grip_y + grip_length_mm / 2.0 + 4,
                          "wooden spoon handle / dowel, drilled for a free-spinning grip", anchor="middle", size=2.0))
    elif tier == "hardware":
        svg.append(_circle(grip_x, grip_y, 9, stroke="blue", dash="1,1"))
        svg.append(_text(grip_x, grip_y + 13, "hardware-store cabinet knob on a threaded rod", anchor="middle", size=2.0))
    else:
        svg.append(_circle(grip_x, grip_y, 11, stroke="blue", dash="1,1"))
        svg.append(_text(grip_x, grip_y + 15, "3D-printed ergonomic handle, free-spinning on a press-fit bearing",
                          anchor="middle", size=2.0))

    svg.append(_text(width / 2.0, height - 2, f"throw {throw_mm:.1f}mm (crank radius)", anchor="middle", size=2.2))
    svg.append("</svg>\n")
    return "".join(svg)
