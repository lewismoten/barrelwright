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

Engraving/joint-style scheme is documented in
docs/design/08-engraving-joints-and-voicing-registration.md:
  - Cut lines: red, fill="none" (the laser/scissors cut path).
  - Engrave/reference lines: blue or green, dashed, fill="none".
  - Four engrave layers (toggleable, see EngraveOptions): Helmholtz dot
    notation + octave on the foot, an optional decorative flourish on the
    front, full ID on the back, and inside-edge joint index letters at
    every panel-to-panel joint (A-A, B-B, ...).
"""
from __future__ import annotations

from dataclasses import dataclass
import re

from .scale import PipeSpec


@dataclass
class EngraveOptions:
    """Which of the four engrave layers to emit. Per docs/design/08-...md,
    layers 1 (foot note), 3 (back ID), and 4 (joint index marks) default
    on; layer 2 (front flourish) is cosmetic-only and defaults off."""
    foot_note: bool = True
    front_flourish: bool = False
    back_id: bool = True
    joint_marks: bool = True


@dataclass
class JointOptions:
    """Panel-edge joint style. Finger joints are only meaningful at the
    makerspace (laser) tier — see docs/design/08-...md's joint-style
    section. material_thickness_mm and kerf_mm drive finger-count/kerf
    compensation when style == 'finger'."""
    style: str = "straight"  # "straight" or "finger"
    material_thickness_mm: float = 3.0
    kerf_mm: float = 0.0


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


def _polyline(points, stroke="purple", stroke_width=0.1, fill="none", dash=None):
    pts = " ".join(f"{x},{y}" for x, y in points)
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<polyline points="{pts}" fill="{fill}" stroke="{stroke}" ' \
           f'stroke-width="{stroke_width}"{dash_attr}/>\n'


def _text(x, y, s, size=3, stroke="black", anchor=None):
    # NOTE: `stroke` here names the text FILL color (SVG <text> is normally
    # filled, not stroked) — kept as the param name for call-site brevity
    # with _rect/_line's `stroke=` convention, but it maps to fill="...".
    anchor_attr = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" font-family="sans-serif"' \
           f' fill="{stroke}"{anchor_attr}>{s}</text>\n'


# --- Engrave layer 1: Helmholtz-style dot notation -------------------------
# Historical convention: c, c', c'' in print (prime marks for octaves up,
# lowercase/uppercase + comma for down); engraved-on-metal scale marking
# traditionally uses a raised/lowered dot in place of the prime mark since a
# dot is far easier to stamp/engrave than a prime glyph. We render it with
# combining diacritics (U+0307 combining dot above, U+0323 combining dot
# below) stacked once per octave of distance from a reference octave (4,
# i.e. middle-C's octave, same convention widely used for "C4" = middle C).
# This is the public-domain Helmholtz pitch notation idea, not an invented
# scheme — see docs/design/08-engraving-joints-and-voicing-registration.md.
_NOTE_RE = re.compile(r"^([A-G])(#?)(-?\d+)$")


def helmholtz_dot_label(note_name: str, reference_octave: int = 4) -> str:
    m = _NOTE_RE.match(note_name)
    if not m:
        return note_name  # fall back to plain name if it doesn't parse
    letter, sharp, octave_s = m.groups()
    octave = int(octave_s)
    diff = octave - reference_octave
    if diff > 0:
        dots = "\u0307" * diff  # combining dot above, once per octave up
    elif diff < 0:
        dots = "\u0323" * (-diff)  # combining dot below, once per octave down
    else:
        dots = ""
    return f"{letter}{dots}{sharp}"


# --- Finger-joint ("castle wall" tab) geometry ------------------------------

def finger_count_for_edge(edge_len_mm: float, nominal_finger_mm: float) -> int:
    """Odd finger count so both ends of an edge match (standard box-joint
    generator rule — see docs/design/08-...md). At least 3."""
    raw = max(1, round(edge_len_mm / max(nominal_finger_mm, 0.1)))
    if raw % 2 == 0:
        raw += 1
    return max(3, raw)


def finger_edge_path(edge_len_mm: float, joints: JointOptions, start_with_tab: bool = True):
    """Returns a list of (seg_len, is_tab) describing a finger-jointed edge,
    tabs grown and slots shrunk by kerf/2 per shoulder so the beam's own
    kerf makes mating parts match (per docs/design/08-...md)."""
    count = finger_count_for_edge(edge_len_mm, joints.material_thickness_mm)
    base = edge_len_mm / count
    half_kerf = joints.kerf_mm / 2.0
    segs = []
    for i in range(count):
        is_tab = (i % 2 == 0) == start_with_tab
        seg = base + half_kerf if is_tab else base - half_kerf
        segs.append((seg, is_tab))
    return segs


def _joint_note(joints: JointOptions) -> str:
    if joints.style == "finger":
        return (f"finger joint — {joints.material_thickness_mm}mm material, "
                 f"kerf {joints.kerf_mm}mm (tabs +kerf/2, slots -kerf/2 per shoulder)")
    return "straight (butt) cut"


# --- Front-panel decorative flourish (engrave layer 2, cosmetic, off by default)

def _flourish_svg(x_cursor, top_y, w, h):
    """A simple repeating chevron pattern scaled to the panel's own width —
    purely decorative, lowest priority of the four engrave layers per
    docs/design/08-...md. Engrave color (not a cut line)."""
    out = []
    step = max(w / 6.0, 3.0)
    y0 = top_y + h * 0.12
    y1 = top_y + h * 0.22
    x = x_cursor + step / 2
    pts = []
    while x < x_cursor + w:
        pts.append((x, y1))
        pts.append((x + step / 2, y0))
        x += step
    if len(pts) >= 2:
        out.append(_polyline(pts, stroke="purple", dash="1,0.5"))
    return "".join(out)


JOINT_LETTERS = ["A", "B", "C", "D"]  # front-right, right-back, back-left, left-front


def pipe_panels_svg(
    pipe: PipeSpec,
    kerf_mm: float = 0.0,
    engrave: EngraveOptions | None = None,
    joints: JointOptions | None = None,
) -> str:
    """
    One SVG containing all flat panels for a single pipe, laid out side by
    side: front (with mouth cutline + windway gap marker), back, left side,
    right side, foot block outline, and — for stopped pipes — the cap.
    Laser-cut lines are RED (cut), engrave/fold reference lines are BLUE or
    GREEN dashed. kerf_mm is added to every outer dimension so a laser
    builder can compensate; leave at 0 for a print-and-cut-by-hand template.
    """
    engrave = engrave or EngraveOptions()
    joints = joints or JointOptions(kerf_mm=kerf_mm)

    w = pipe.width_mm + kerf_mm
    d = pipe.depth_mm + kerf_mm
    body_h = pipe.total_length_mm - pipe.foot_bore_mm  # body above the foot block
    foot_h = pipe.foot_bore_mm + 10  # foot block height, a little taller than the bore for gluing margin
    languid_rabbet_h = 0.0
    if getattr(pipe, "languid_thickness_mm", None):
        languid_rabbet_h = pipe.languid_thickness_mm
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
    panel_x = {}
    for name, pw, ph in panels:
        panel_x[name] = (x_cursor, pw, ph)

        if joints.style == "finger" and name in ("front", "back", "left", "right"):
            svg.append(_finger_panel_outline(x_cursor, 10, pw, ph, joints))
        else:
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
            if engrave.front_flourish:
                svg.append(_flourish_svg(x_cursor, 10, pw, ph))

        if name == "back" and engrave.back_id:
            id_lines = [
                f"{pipe.note_name}  MIDI {pipe.midi_note}  {pipe.frequency_hz} Hz  {pipe.cap_or_open}",
            ]
            for i, line_s in enumerate(id_lines):
                svg.append(_text(x_cursor + 2, 10 + ph / 2 + i * 4, line_s, size=3.0, stroke="darkgreen"))

        if name == "foot":
            bore_x = x_cursor + pw / 2 - pipe.foot_bore_mm / 2
            svg.append(_rect(bore_x, 10 + ph - pipe.foot_bore_mm - 2, pipe.foot_bore_mm, pipe.foot_bore_mm, stroke="orange"))
            svg.append(_text(x_cursor + 1, 10 + ph - pipe.foot_bore_mm - 4, f"feed bore {pipe.foot_bore_mm}mm", size=2.2))

            if languid_rabbet_h > 0:
                # Languid-register rabbet: a stepped shelf sized to the
                # configured languid thickness so the languid can only
                # seat flush at one depth (docs/design/08-...md, item 1).
                rabbet_y = 10 + 2
                svg.append(_line(x_cursor, rabbet_y, x_cursor + pw, rabbet_y, stroke="green", dash="1.5,1"))
                svg.append(_rect(x_cursor, rabbet_y, pw, languid_rabbet_h, stroke="green"))
                svg.append(_text(x_cursor + 1, rabbet_y + languid_rabbet_h + 3,
                                  f"languid-register rabbet, depth {languid_rabbet_h}mm", size=1.8))

            if engrave.foot_note:
                dot_label = helmholtz_dot_label(pipe.note_name)
                svg.append(_text(x_cursor + pw / 2, 10 + ph - pipe.foot_bore_mm - 10, dot_label,
                                  size=6, stroke="darkgreen", anchor="middle"))

        x_cursor += pw + gap

    if engrave.joint_marks:
        svg.append(_joint_marks_svg(panel_x))

    svg.append(_text(2, total_height - 2, f"Joint style: {_joint_note(joints)}", size=2.0))
    svg.append("</svg>\n")
    return "".join(svg)


def _finger_panel_outline(x, y, w, h, joints: JointOptions) -> str:
    """Draw a panel outline with finger-jointed top/bottom edges (the
    panel-to-panel joint edges in this layout are the left/right vertical
    edges where adjacent side panels meet; top/bottom stay straight since
    they join the foot/cap). Rendered as a cut-color polyline."""
    segs = finger_edge_path(w, joints, start_with_tab=True)
    pts_top = [(x, y)]
    cx = x
    up = True
    for seg, is_tab in segs:
        depth = joints.material_thickness_mm * 0.6
        cy = y if is_tab else y - depth
        pts_top.append((cx, cy))
        cx += seg
        pts_top.append((cx, cy))
    pts_top.append((x + w, y))
    full = [(x, y + h), (x, y)] + pts_top[1:] + [(x + w, y + h), (x, y + h)]
    return _polyline(full, stroke="red", dash=None)


def _joint_marks_svg(panel_x: dict) -> str:
    """Inside-edge index-letter marks at every panel-to-panel joint, per
    docs/design/08-...md item 4: front-right(A), right-back(B),
    back-left(C), left-front(D). Placed near the mating edge, just inside
    the panel outline (so on the finished assembly they sit on the glue
    face, not the visible outside face) — this 2D flat-layout representation
    labels both members of each pair with the same letter but does not
    mirror the glyph for a true inside-face engrave; a builder engraving
    this on the actual inside face should mirror the text when transferring."""
    order = ["front", "right", "back", "left"]
    out = []
    for i in range(4):
        a_name = order[i]
        b_name = order[(i + 1) % 4]
        if a_name not in panel_x or b_name not in panel_x:
            continue
        letter = JOINT_LETTERS[i]
        ax, aw, ah = panel_x[a_name]
        bx, bw, bh = panel_x[b_name]
        # mark near the right edge of panel a (the edge facing panel b)
        out.append(_text(ax + aw - 4, 10 + ah - 4, letter, size=2.6, stroke="brown"))
        # mark near the left edge of panel b (the edge facing panel a)
        out.append(_text(bx + 2, 10 + bh - 4, letter, size=2.6, stroke="brown"))
    return "".join(out)


# --- Separately-output windway-gap shim + hose-collar parts ----------------
# Per docs/design/08-...md item 2 and item 4: a shim cut to the pipe's own
# computed windway_gap_mm (not eyeballed), and a hose-collar footprint sized
# to the pipe's own computed minimum feed bore. True 3D nozzle geometry
# (angled barb into the foot chamber) needs a real STL exporter, which does
# not exist in this repo yet (see docs/progress.md) — until then this is a
# flat profile/footprint only, clearly labeled as such.

def windway_shim_svg(pipe: PipeSpec, shim_material_mm: float = 1.0) -> str:
    """A standalone cuttable shim sized to pipe.windway_gap_mm (its own
    thickness is the shim material's sheet thickness, shim_material_mm, just
    for layout/label purposes — the functional dimension is the gap width
    printed on the part)."""
    w = pipe.width_mm
    h = max(pipe.windway_gap_mm * 6, 10)  # draw it tall enough to read the label
    svg = [_svg_header(w + 20, h + 20)]
    svg.append(_rect(10, 10, w, pipe.windway_gap_mm * 4))
    svg.append(_text(10, 7, f"{pipe.note_name} windway-gap shim — gap {pipe.windway_gap_mm}mm "
                             f"(shim stock {shim_material_mm}mm)", size=2.4))
    svg.append("</svg>\n")
    return "".join(svg)


def hose_collar_svg(pipe: PipeSpec) -> str:
    """Flat profile/footprint of a friction-fit hose collar sized to the
    pipe's computed minimum feed bore (pipe.foot_bore_mm). NOTE: this is a
    flat footprint, not real 3D collar/nozzle geometry — that needs the STL
    exporter (not yet built, see docs/progress.md). Outer ring drawn at
    bore + 4mm wall thickness as a conservative flat-stock placeholder."""
    bore = pipe.foot_bore_mm
    outer = bore + 8.0
    svg = [_svg_header(outer + 10, outer + 10)]
    cx = cy = outer / 2 + 5
    svg.append(f'<circle cx="{cx}" cy="{cy}" r="{outer/2}" fill="none" stroke="red" stroke-width="0.1"/>\n')
    svg.append(f'<circle cx="{cx}" cy="{cy}" r="{bore/2}" fill="none" stroke="orange" stroke-width="0.1"/>\n')
    svg.append(_text(2, 6, f"{pipe.note_name} hose collar — bore {bore}mm "
                           f"(flat footprint; real 3D nozzle needs STL exporter)", size=2.2))
    svg.append("</svg>\n")
    return "".join(svg)
