"""
spool_box.py — parametric spool (end discs + core) and roll storage box,
with engraved labeling, per docs/design/05-program-readers-and-roll-
options.md's "Spools and the roll box" section.

Mirrors the tools/pipe_scale shape (dataclasses in, SVG out, engraving
reused rather than reinvented) and reuses tools/pipe_scale/svg_export.py's
existing cut/engrave helpers and finger-joint geometry directly instead of
duplicating font/stroke/joint handling.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipe_scale.svg_export import (
    _svg_header, _text, _line, _rect,
    _finger_panel_outline, _joint_note,
    JointOptions,
)


@dataclass
class SpoolBoxConfig:
    """Material tier follows docs/design/03-materials-matrix.md's
    Program reader row (trash/hardware/makerspace); every dimension below
    is a config field, nothing here is hardcoded into the generator."""
    material_thickness_mm: float = 3.0
    flange_margin_mm: float = 6.0     # end disc extends this far past the wound roll's own radius
    spindle_bore_mm: float = 6.0      # center hole in end discs, sized to the take-up spindle
    min_bend_radius_mm: float = 25.0  # the CHOSEN roll material's minimum bend radius (docs/design/05-...md roll-material tiers)
    roll_material_thickness_mm: float = 0.25  # thickness of the punched roll stock itself
    box_clearance_mm: float = 8.0     # extra room inside the box around the wound spool
    tier: str = "trash"               # trash / hardware / makerspace
    joint_style: str = "straight"     # box joint style; "finger" only meaningful at makerspace tier

    @classmethod
    def from_dict(cls, d: dict) -> "SpoolBoxConfig":
        known = {f: d[f] for f in cls.__dataclass_fields__ if f in d}
        return cls(**known)


def min_core_diameter_mm(min_bend_radius_mm: float, safety_factor: float = 1.1) -> float:
    """The smallest core diameter the roll material can wrap around without
    cracking, with a small safety margin over the material's own spec'd
    minimum bend radius — see docs/design/05-...md: 'The core diameter sets
    the minimum bend radius the roll material has to tolerate ... worth
    checking against the chosen roll material's own minimum-bend-radius
    spec before finalizing a core size, not just picking a size that looks
    right.'"""
    return 2.0 * min_bend_radius_mm * safety_factor


def check_core_bend_radius(core_diameter_mm: float, min_bend_radius_mm: float) -> list[str]:
    """Warn if a chosen/overridden core diameter is tighter than the roll
    material can actually tolerate."""
    actual_radius = core_diameter_mm / 2.0
    if actual_radius < min_bend_radius_mm:
        return [
            f"core radius {actual_radius:.1f}mm is tighter than the roll "
            f"material's minimum bend radius ({min_bend_radius_mm:.1f}mm) — "
            f"increase core_diameter_mm or choose a more flexible roll "
            f"material (docs/design/05-...md roll-material tiers)"
        ]
    return []


def wound_diameter_mm(roll_length_mm: float, core_diameter_mm: float, material_thickness_mm: float) -> float:
    """Outer diameter of the wound roll, from the standard rolled-material
    relationship: the roll's cross-sectional annulus area (pi/4 * (D_out^2
    - D_core^2)) equals the unrolled length times the material's own
    thickness (L * t) — general rolled-stock geometry, not anything
    specific to this project."""
    area_term = (4.0 * roll_length_mm * material_thickness_mm) / math.pi
    return math.sqrt(core_diameter_mm ** 2 + area_term)


@dataclass
class SpoolSpec:
    core_diameter_mm: float
    end_disc_diameter_mm: float
    spindle_bore_mm: float
    roll_width_mm: float
    wound_diameter_mm: float


def compute_spool(roll_length_mm: float, roll_width_mm: float, cfg: SpoolBoxConfig,
                   core_diameter_mm: float | None = None) -> SpoolSpec:
    if core_diameter_mm is None:
        core_diameter_mm = min_core_diameter_mm(cfg.min_bend_radius_mm)
    wound_d = wound_diameter_mm(roll_length_mm, core_diameter_mm, cfg.roll_material_thickness_mm)
    end_disc_d = wound_d + 2.0 * cfg.flange_margin_mm
    return SpoolSpec(
        core_diameter_mm=round(core_diameter_mm, 2),
        end_disc_diameter_mm=round(end_disc_d, 2),
        spindle_bore_mm=cfg.spindle_bore_mm,
        roll_width_mm=roll_width_mm,
        wound_diameter_mm=round(wound_d, 2),
    )


@dataclass
class BoxSpec:
    length_mm: float   # along the spool's axis (= roll width + walls + clearance)
    width_mm: float    # across the wound diameter
    height_mm: float   # across the wound diameter (box is square in cross-section)
    wall_thickness_mm: float


def compute_box(spool: SpoolSpec, cfg: SpoolBoxConfig) -> BoxSpec:
    length = spool.roll_width_mm + 2.0 * cfg.material_thickness_mm + cfg.box_clearance_mm
    inner = spool.wound_diameter_mm + cfg.box_clearance_mm
    side = inner + 2.0 * cfg.material_thickness_mm
    return BoxSpec(
        length_mm=round(length, 2),
        width_mm=round(side, 2),
        height_mm=round(side, 2),
        wall_thickness_mm=cfg.material_thickness_mm,
    )


def label_lines(title: str, duration_s: float | None, note_count: int, roll_width_mm: float) -> list[str]:
    """Title/duration/note-count+scale label text, per docs/design/05-...md
    'Engraving on both' — e.g. 'Twinkle Twinkle Little Star', '0:29',
    '20-note / 140mm'."""
    lines = [title]
    if duration_s is not None:
        m, s = divmod(round(duration_s), 60)
        lines.append(f"{m}:{s:02d}")
    lines.append(f"{note_count}-note / {roll_width_mm:g}mm")
    return lines


# --- SVG export ----------------------------------------------------------

def _circle(cx: float, cy: float, r: float, stroke: str = "red", stroke_width: float = 0.15, fill: str = "none") -> str:
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>\n'


def spool_end_disc_svg(spool: SpoolSpec, labels: list[str]) -> str:
    """One end disc: outer cut circle, center spindle-bore circle, engraved
    label text in the same dark-green engrave color used on pipe backs."""
    r = spool.end_disc_diameter_mm / 2.0
    pad = 10.0
    size = spool.end_disc_diameter_mm + pad * 2
    cx = cy = size / 2.0
    svg = [_svg_header(size, size)]
    svg.append(_circle(cx, cy, r))
    svg.append(_circle(cx, cy, spool.spindle_bore_mm / 2.0, stroke="orange"))
    for i, line in enumerate(labels):
        svg.append(_text(cx, cy + r - 8.0 - i * 4.5, line, size=3.4, stroke="darkgreen", anchor="middle"))
    svg.append(_text(2, size - 2, f"end disc — {spool.end_disc_diameter_mm}mm dia, "
                                   f"{spool.spindle_bore_mm}mm spindle bore", size=2.0))
    svg.append("</svg>\n")
    return "".join(svg)


def core_wrap_svg(spool: SpoolSpec, wrap_material_thickness_mm: float = 1.0) -> str:
    """Flat-stock core as a rolled tube (trash/hardware tier): a rectangle
    sized to the core's own circumference x the roll width, rolled into a
    tube of spool.core_diameter_mm and glued at the marked overlap seam.
    Hardware/makerspace tiers may substitute a plain wooden dowel of the
    same diameter instead — this part is an option, not a requirement,
    noted directly on the part."""
    circumference = math.pi * spool.core_diameter_mm
    overlap = 10.0
    w = circumference + overlap
    h = spool.roll_width_mm
    svg = [_svg_header(w + 4, h + 14)]
    svg.append(_rect(2, 12, w, h))
    svg.append(_line(2 + circumference, 12, 2 + circumference, 12 + h, stroke="green", dash="2,1"))
    svg.append(_text(2, 8, f"core wrap — roll to {spool.core_diameter_mm:.1f}mm dia, "
                            f"glue the last {overlap:.0f}mm overlap "
                            f"(or substitute a {spool.core_diameter_mm:.1f}mm dowel)", size=2.4))
    svg.append("</svg>\n")
    return "".join(svg)


_BOX_PANELS = ["lid", "floor", "front", "back", "left", "right"]


def roll_box_svg(box: BoxSpec, labels: list[str], joints: JointOptions | None = None) -> str:
    """Six flat panels (lid/floor/front/back/left/right), straight or
    finger-jointed per `joints.style` — reuses the exact same finger-joint
    geometry (`_finger_panel_outline`) and joint-style label
    (`_joint_note`) as tools/pipe_scale/svg_export.py's pipe panels,
    instead of a second implementation."""
    joints = joints or JointOptions(style="straight", material_thickness_mm=box.wall_thickness_mm)

    panels = [
        ("lid", box.length_mm, box.width_mm),
        ("floor", box.length_mm, box.width_mm),
        ("front", box.length_mm, box.height_mm),
        ("back", box.length_mm, box.height_mm),
        ("left", box.width_mm, box.height_mm),
        ("right", box.width_mm, box.height_mm),
    ]
    gap = 10.0
    total_width = sum(p[1] for p in panels) + gap * (len(panels) - 1)
    total_height = max(p[2] for p in panels) + 24.0

    svg = [_svg_header(total_width, total_height)]
    x = 0.0
    for name, pw, ph in panels:
        if joints.style == "finger":
            svg.append(_finger_panel_outline(x, 10, pw, ph, joints))
        else:
            svg.append(_rect(x, 10, pw, ph))
        svg.append(_text(x, 7, name, size=2.4))

        if name == "lid":
            for i, line in enumerate(labels):
                svg.append(_text(x + pw / 2.0, 10 + ph / 2.0 + i * 4.5 - (len(labels) - 1) * 2.25,
                                  line, size=3.0, stroke="darkgreen", anchor="middle"))
        x += pw + gap

    svg.append(_text(2, total_height - 2, f"Joint style: {_joint_note(joints)}", size=2.0))
    svg.append("</svg>\n")
    return "".join(svg)
