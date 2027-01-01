"""
svg_export.py — cuttable flat-pattern SVGs for bellows, reservoir, and
pressure box, sized from wind_system.sizing's real sizing numbers (not
guessed dimensions).

Same drawing conventions as tools/pipe_scale/svg_export.py: millimeter units
(viewBox 1:1 to mm), red outline = cut line, blue/green dashed = fold or
reference line, text labels in black/green. Units/physics are first-
principles (volume -> board area -> footprint), not copied from any plan set
(see docs/research/sources.md).

Three material tiers per docs/design/03-materials-matrix.md:
  - trash:      layered cardboard/corrugated board + cloth-hinge gussets,
                duct-tape airtight layer, weighted-board reservoir top.
  - hardware:   1/4" (6mm) plywood rigid panels, rubberized-cloth/vinyl
                bellows gusset, hardware-store spring/weight reservoir top.
  - makerspace: laser-cut plywood/acrylic frame, flexible rubber/silicone
                bladder bellows option, 3D-printed calibrated reservoir
                weight shell.
"""
from __future__ import annotations

from dataclasses import dataclass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # allow `from pipe_scale import ...`

from pipe_scale.scale import PipeSpec  # noqa: E402
from wind_system.sizing import (  # noqa: E402
    BellowsSizing, ReservoirSizing, DEFAULT_BELLOWS_STROKE_HEIGHT_MM,
    DEFAULT_RESERVOIR_WORKING_HEIGHT_MM, weighted_top_load_kg,
)

MATERIAL_THICKNESS_MM = {
    "trash": 1.2,       # layered corrugated board, laminated
    "hardware": 6.0,    # 1/4" plywood
    "makerspace": 4.0,  # laser-cut plywood/acrylic
}

MATERIAL_KERF_MM = {
    "trash": 0.0,       # scissors/utility knife, no kerf to compensate
    "hardware": 0.0,    # hand/power tools, no kerf to compensate
    "makerspace": 0.15, # laser kerf, matches fabrication.laser_kerf_mm default
}

MATERIAL_LABELS = {
    "trash": "trash/thrift: layered cardboard + cloth hinge + duct-tape seal",
    "hardware": "hardware: plywood panels + rubberized-cloth/vinyl gusset",
    "makerspace": "makerspace: laser-cut plywood/acrylic + rubber/silicone bladder option",
}


def _svg_header(width_mm: float, height_mm: float) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width_mm}mm" height="{height_mm}mm" '
        f'viewBox="0 0 {width_mm} {height_mm}">\n'
    )


def _rect(x, y, w, h, stroke="red", fill="none", stroke_width=0.15):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" ' \
           f'fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>\n'


def _line(x1, y1, x2, y2, stroke="blue", stroke_width=0.15, dash=None):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" ' \
           f'stroke="{stroke}" stroke-width="{stroke_width}"{dash_attr}/>\n'


def _polyline(points, stroke="purple", stroke_width=0.15, fill="none", dash=None):
    pts = " ".join(f"{x},{y}" for x, y in points)
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<polyline points="{pts}" fill="{fill}" stroke="{stroke}" ' \
           f'stroke-width="{stroke_width}"{dash_attr}/>\n'


def _circle(cx, cy, r, stroke="orange", fill="none", stroke_width=0.15):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>\n'


def _text(x, y, s, size=3, fill="black", anchor=None):
    anchor_attr = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" font-family="sans-serif"' \
           f' fill="{fill}"{anchor_attr}>{s}</text>\n'


def _validate_tier(material_tier: str) -> str:
    if material_tier not in MATERIAL_THICKNESS_MM:
        raise ValueError(f"unknown material tier {material_tier!r}; expected one of {list(MATERIAL_THICKNESS_MM)}")
    return material_tier


# --- Bellows -----------------------------------------------------------------

@dataclass
class BellowsLayout:
    """Derived flat-pattern dimensions for one feeder bellows wedge."""
    board_width_mm: float
    board_length_mm: float
    stroke_height_mm: float
    material_tier: str
    material_thickness_mm: float
    kerf_mm: float
    displacement_per_stroke_liters: float


def bellows_layout(
    bellows: BellowsSizing,
    material_tier: str = "trash",
    stroke_height_mm: float = DEFAULT_BELLOWS_STROKE_HEIGHT_MM,
    board_aspect_ratio: float = 1.0,
) -> BellowsLayout:
    """
    Converts a required stroke *volume* (from sizing.py's real physics) into
    a top/bottom rigid-board footprint: a hinged wedge bellows sweeps
    (approximately) board_area * stroke_height per stroke (an approximation
    — the true wedge geometry sweeps a tapering volume, not a perfect prism,
    since the hinge end barely moves — so this is intentionally a slight
    over-estimate of required board area, labeled as such, erring toward "a
    bit more air than the physics demands" rather than under-building).

    board_aspect_ratio = length / width, a layout choice (1.0 = square
    board), not a physical constant.
    """
    material_tier = _validate_tier(material_tier)
    board_area_m2 = bellows.displacement_per_stroke_m3 / (stroke_height_mm / 1000.0)
    board_area_mm2 = board_area_m2 * 1e6
    board_width_mm = (board_area_mm2 / board_aspect_ratio) ** 0.5
    board_length_mm = board_width_mm * board_aspect_ratio
    return BellowsLayout(
        board_width_mm=round(board_width_mm, 1),
        board_length_mm=round(board_length_mm, 1),
        stroke_height_mm=stroke_height_mm,
        material_tier=material_tier,
        material_thickness_mm=MATERIAL_THICKNESS_MM[material_tier],
        kerf_mm=MATERIAL_KERF_MM[material_tier],
        displacement_per_stroke_liters=bellows.displacement_per_stroke_liters,
    )


def bellows_svg(layout: BellowsLayout) -> str:
    """
    One SVG containing: top board, bottom board (both rigid rectangles, same
    footprint), and the unrolled trapezoidal accordion-fold gusset (the
    flexible airtight side wall connecting them) laid flat with its
    zig-zag fold lines marked — per docs/research/03-...md's "hinged-board-
    and-gusset" bellows construction, gusset material per tier (cloth+tape
    trash tier, rubberized cloth/vinyl hardware tier, rigid accordion-folded
    laser panels hinged with cloth tape at the makerspace tier).
    """
    w = layout.board_width_mm + layout.kerf_mm
    h = layout.board_length_mm + layout.kerf_mm
    gap = 15.0

    # The gusset unrolled flat is a trapezoid: its long parallel edge is the
    # board's own perimeter-ish run length (approximated here as the board's
    # length, the side that hinges), its short edge shrinks by the stroke
    # height's worth of fold take-up, and its height is the diagonal needed
    # to span from fully-closed to fully-open — a flat-pattern approximation
    # (the true unrolled shape of a multi-fold wedge gusset is closer to a
    # stepped zig-zag than a clean trapezoid), clearly labeled as such.
    gusset_long_edge = h
    gusset_short_edge = max(h - layout.stroke_height_mm * 0.6, h * 0.3)
    gusset_height = (layout.stroke_height_mm ** 2 + (gusset_long_edge - gusset_short_edge) ** 2) ** 0.5

    total_width = w + gap + w + gap + gusset_long_edge
    total_height = max(h, gusset_height) + 30

    svg = [_svg_header(total_width, total_height)]

    x = 0.0
    svg.append(_rect(x, 15, w, h))
    svg.append(_text(x, 11, f"Top board ({layout.board_width_mm}x{layout.board_length_mm}mm, "
                             f"{layout.material_thickness_mm}mm {layout.material_tier})", size=2.6))
    # hinge edge marker along one short edge
    svg.append(_line(x, 15, x + w, 15, stroke="green", dash="2,1"))
    svg.append(_text(x + 1, 13, "hinge edge", size=2.0, fill="darkgreen"))

    x += w + gap
    svg.append(_rect(x, 15, w, h))
    svg.append(_text(x, 11, f"Bottom board ({layout.board_width_mm}x{layout.board_length_mm}mm, "
                             f"{layout.material_thickness_mm}mm {layout.material_tier})", size=2.6))
    svg.append(_line(x, 15, x + w, 15, stroke="green", dash="2,1"))
    svg.append(_text(x + 1, 13, "hinge edge", size=2.0, fill="darkgreen"))
    # inlet/outlet valve hole, flap check valve per materials matrix
    valve_r = max(layout.board_width_mm * 0.08, 8.0)
    svg.append(_circle(x + w / 2, 15 + h / 2, valve_r, stroke="orange"))
    svg.append(_text(x + w / 2, 15 + h / 2 + valve_r + 4,
                      "inlet valve (flap check valve, per materials matrix)", size=2.0, anchor="middle"))

    x += w + gap
    # gusset trapezoid, drawn point up-down as a single flat piece with fold
    # lines subdividing it into the zig-zag bellows folds.
    top_y = 15
    bot_y = 15 + gusset_height
    half_diff = (gusset_long_edge - gusset_short_edge) / 2.0
    trap = [
        (x, top_y),
        (x + gusset_long_edge, top_y),
        (x + gusset_long_edge - half_diff, bot_y),
        (x + half_diff, bot_y),
        (x, top_y),
    ]
    svg.append(_polyline(trap, stroke="red"))
    fold_count = 4  # zig-zag accordion folds — a layout choice, not a physical constant
    for i in range(1, fold_count):
        frac = i / fold_count
        fy = top_y + gusset_height * frac
        fx0 = x + half_diff * frac
        fx1 = x + gusset_long_edge - half_diff * frac
        svg.append(_line(fx0, fy, fx1, fy, stroke="blue", dash="1,1"))
    svg.append(_text(x, top_y - 4,
                      f"Gusset (unrolled, approx trapezoid) — {layout.material_tier} tier: "
                      f"{MATERIAL_LABELS[layout.material_tier]}", size=2.4))
    svg.append(_text(x, top_y - 1, "fold lines = blue dashed; cloth hinge underneath, "
                                    "airtight layer (tape/rubberized cloth/bladder) over it", size=1.9))

    svg.append(_text(2, total_height - 2,
                      f"Displacement/stroke: {layout.displacement_per_stroke_liters:.2f} L "
                      f"at stroke height {layout.stroke_height_mm}mm. Kerf {layout.kerf_mm}mm.", size=2.2))
    svg.append("</svg>\n")
    return "".join(svg)


# --- Reservoir -----------------------------------------------------------------

@dataclass
class ReservoirLayout:
    length_mm: float
    width_mm: float
    working_height_mm: float
    material_tier: str
    material_thickness_mm: float
    kerf_mm: float
    buffer_volume_liters: float
    weight_kg: float


def reservoir_layout(
    reservoir: ReservoirSizing,
    material_tier: str = "trash",
    working_height_mm: float = DEFAULT_RESERVOIR_WORKING_HEIGHT_MM,
    plan_aspect_ratio: float = 1.4,
    pressure_mm_wc: float = 30.0,
) -> ReservoirLayout:
    """
    Converts the required buffer *volume* into a box footprint at the given
    working (lid-travel) height, plan_aspect_ratio = length/width (a layout
    choice). Also computes the weighted-top mass needed to hold
    pressure_mm_wc over that footprint, per
    weighted_top_load_kg()/docs/research/03-...md's W ~= 5.2*A*P relationship
    (documented as the project's counterweight-trim option even though the
    default design is sprung — see that doc — included here so a weighted-
    tier build has a real number to start from).
    """
    material_tier = _validate_tier(material_tier)
    volume_m3 = reservoir.buffer_volume_m3
    plan_area_m2 = volume_m3 / (working_height_mm / 1000.0)
    width_mm = (plan_area_m2 * 1e6 / plan_aspect_ratio) ** 0.5
    length_mm = width_mm * plan_aspect_ratio
    weight_kg = weighted_top_load_kg(plan_area_m2, pressure_mm_wc)
    return ReservoirLayout(
        length_mm=round(length_mm, 1),
        width_mm=round(width_mm, 1),
        working_height_mm=working_height_mm,
        material_tier=material_tier,
        material_thickness_mm=MATERIAL_THICKNESS_MM[material_tier],
        kerf_mm=MATERIAL_KERF_MM[material_tier],
        buffer_volume_liters=reservoir.buffer_volume_liters,
        weight_kg=round(weight_kg, 3),
    )


def reservoir_svg(layout: ReservoirLayout) -> str:
    """
    Weighted, hinged-top box: bottom panel, front/back/left/right side
    panels (fixed height = working_height_mm), and a separate hinged lid
    panel sized to the same footprint plus an overhang lip. Includes the
    required spring-loaded relief/spill valve marker (per
    docs/research/03-...md, "required sub-part, not optional") and a printed
    weighted-top mass figure.
    """
    L = layout.length_mm + layout.kerf_mm
    W = layout.width_mm + layout.kerf_mm
    H = layout.working_height_mm
    gap = 12.0

    panels = [
        ("bottom", L, W),
        ("front", L, H),
        ("back", L, H),
        ("left", W, H),
        ("right", W, H),
        ("lid", L + 10, W + 10),
    ]
    total_width = sum(p[1] for p in panels) + gap * (len(panels) - 1)
    total_height = max(p[2] for p in panels) + 35

    svg = [_svg_header(total_width, total_height)]
    x = 0.0
    for name, pw, ph in panels:
        svg.append(_rect(x, 20, pw, ph))
        svg.append(_text(x, 16, f"{name} ({pw:.1f}x{ph:.1f}mm)", size=2.6))

        if name == "lid":
            svg.append(_line(x, 20, x + pw, 20, stroke="green", dash="2,1"))
            svg.append(_text(x + 1, 18, "hinge edge", size=2.0, fill="darkgreen"))
            valve_r = max(layout.length_mm * 0.04, 6.0)
            vcx, vcy = x + pw * 0.75, 20 + ph * 0.3
            svg.append(_circle(vcx, vcy, valve_r, stroke="orange"))
            svg.append(_text(vcx, vcy + valve_r + 4,
                              "relief/spill valve (spring-loaded, required — see 03-wind-system-...md)",
                              size=1.8, anchor="middle"))
            svg.append(_text(x + 2, 20 + ph + 5,
                              f"weighted-top trim load (sprung default + trim): ~{layout.weight_kg} kg "
                              f"over this footprint, per W ~= 5.2*A*P", size=2.0))

        x += pw + gap

    svg.append(_text(2, total_height - 10,
                      f"Material tier: {layout.material_tier} — {MATERIAL_LABELS[layout.material_tier]}", size=2.2))
    svg.append(_text(2, total_height - 6,
                      f"Working height {layout.working_height_mm}mm, buffer volume "
                      f"{layout.buffer_volume_liters:.2f} L, kerf {layout.kerf_mm}mm.", size=2.2))
    svg.append(_text(2, total_height - 2,
                      "Box joints/seams: glue + mechanically-retained lid gasket, not glued "
                      "(see 03-materials-matrix.md air-tightness notes).", size=1.9))
    svg.append("</svg>\n")
    return "".join(svg)


# --- Pressure box --------------------------------------------------------------

@dataclass
class PressureBoxLayout:
    length_mm: float
    depth_mm: float
    height_mm: float
    material_tier: str
    material_thickness_mm: float
    kerf_mm: float
    feed_holes: list[dict]


PRESSURE_BOX_SPACING_MM = 6.0
# Clearance between adjacent pipes' feed holes for the hose-barb/valve
# mechanism per note — a practical layout allowance, not a physical constant.
PRESSURE_BOX_HEIGHT_MM = 120.0
# Assumed interior height, enough to hold the tracker/valve mechanism per
# docs/design/02-build-stages.md stage 5 — a practical starting allowance,
# adjustable once the valve mechanism itself is designed (not yet built,
# see docs/progress.md).


def pressure_box_layout(rank: list[PipeSpec], material_tier: str = "trash") -> PressureBoxLayout:
    """
    Footprint sized from the *actual* pipe count/footprint (their foot_bore
    and width from tools/pipe_scale), not a fixed assumed size — directly
    answering the brief's "bass pipes don't fit" failure mode
    (docs/research/05-known-failure-modes-and-lessons.md item 6, referenced
    in docs/design/02-build-stages.md stage 13).
    """
    material_tier = _validate_tier(material_tier)
    ordered = sorted(rank, key=lambda p: p.midi_note)
    length_mm = sum(p.width_mm for p in ordered) + PRESSURE_BOX_SPACING_MM * (len(ordered) + 1)
    depth_mm = max((p.depth_mm for p in ordered), default=50.0) + 2 * PRESSURE_BOX_SPACING_MM
    feed_holes = [
        {"midi_note": p.midi_note, "note_name": p.note_name, "bore_mm": p.foot_bore_mm, "pipe_width_mm": p.width_mm}
        for p in ordered
    ]
    return PressureBoxLayout(
        length_mm=round(length_mm, 1),
        depth_mm=round(depth_mm, 1),
        height_mm=PRESSURE_BOX_HEIGHT_MM,
        material_tier=material_tier,
        material_thickness_mm=MATERIAL_THICKNESS_MM[material_tier],
        kerf_mm=MATERIAL_KERF_MM[material_tier],
        feed_holes=feed_holes,
    )


def pressure_box_svg(layout: PressureBoxLayout) -> str:
    """
    Top panel (one feed hole per pipe, positioned and bored to that pipe's
    own computed foot_bore_mm and pitched by its own width), plus the four
    side panels and bottom, flat-pattern laid out side by side. One
    inspection-window cutout on the front panel (materials matrix: plastic
    food-lid/acrylic offcut window, contact-cement seal, mechanically
    retained lid gasket).
    """
    L = layout.length_mm + layout.kerf_mm
    D = layout.depth_mm + layout.kerf_mm
    H = layout.height_mm
    gap = 15.0

    panels = [("bottom", L, D), ("front", L, H), ("back", L, H), ("left", D, H), ("right", D, H), ("top", L, D)]
    total_width = sum(p[1] for p in panels) + gap * (len(panels) - 1)
    total_height = max(p[2] for p in panels) + 35

    svg = [_svg_header(total_width, total_height)]
    x = 0.0
    for name, pw, ph in panels:
        svg.append(_rect(x, 20, pw, ph))
        svg.append(_text(x, 16, f"{name} ({pw:.1f}x{ph:.1f}mm)", size=2.6))

        if name == "top":
            cursor = x + PRESSURE_BOX_SPACING_MM
            for hole in layout.feed_holes:
                hole_cx = cursor + hole["pipe_width_mm"] / 2.0
                hole_cy = 20 + ph / 2.0
                r = hole["bore_mm"] / 2.0
                svg.append(_circle(hole_cx, hole_cy, r, stroke="orange"))
                svg.append(_text(hole_cx, hole_cy + r + 4, hole["note_name"], size=2.0, anchor="middle"))
                cursor += hole["pipe_width_mm"] + PRESSURE_BOX_SPACING_MM

        if name == "front":
            win_w = min(pw * 0.3, 80.0)
            win_h = min(ph * 0.5, 60.0)
            svg.append(_rect(x + pw / 2 - win_w / 2, 20 + ph / 2 - win_h / 2, win_w, win_h, stroke="cyan"))
            svg.append(_text(x + pw / 2, 20 + ph / 2 + win_h / 2 + 5,
                              "inspection window (acrylic/plastic-lid, contact-cement seal, "
                              "retained gasket lid)", size=1.8, anchor="middle"))

        x += pw + gap

    svg.append(_text(2, total_height - 10,
                      f"Material tier: {layout.material_tier} — {MATERIAL_LABELS[layout.material_tier]}", size=2.2))
    svg.append(_text(2, total_height - 6,
                      f"Sized for {len(layout.feed_holes)} pipes, footprint {layout.length_mm}x"
                      f"{layout.depth_mm}mm, interior height {layout.height_mm}mm, kerf {layout.kerf_mm}mm.",
                      size=2.2))
    svg.append(_text(2, total_height - 2,
                      "Each feed hole bored to that note's own computed foot_bore_mm from pipes.json.",
                      size=1.9))
    svg.append("</svg>\n")
    return "".join(svg)
