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


# --- Cardboard/trash-tier folded net layout ---------------------------------
# Per Lewis's real-world build feedback: a cardboard builder does not cut 4
# separate rectangles + a separate foot block + a separate cap and then seal
# every resulting edge — that's how a *rigid-panel* (hardware/makerspace)
# build is assembled, where separate pieces genuinely make sense because the
# material is stiff enough to hold its own corners and the joints are
# engineered (finger/box joints, docs/design/08-...md). Cardboard is the
# opposite: it's flexible sheet stock, so the way builders actually make
# cardboard ducts/boxes is a single flat net — one piece, scored at fold
# lines, wrapped around into a tube, closed with exactly ONE glued/taped
# seam, with integrated flaps folded in to close the bottom. This section
# is that layout, used only for the trash/cardboard material tier (see
# cli.py's per-pipe material-tier selection and docs/design/03-materials-
# matrix.md). Hardware and makerspace tiers keep the existing multi-panel
# layout above, where rigid separate panels + finger joints/rabbets already
# make sense and are assumed by docs/design/08-...md.
CARDBOARD_THICKNESS_MM = 1.5  # matches viewer/svg_export.js's BODY_MATERIALS.trash
CARDBOARD_TAB_MM = CARDBOARD_THICKNESS_MM * 2.0  # same "2x material thickness" rule of
# thumb as the multi-panel layout's glued-overlap tab — see viewer/svg_export.js's
# header comment; not a sourced constant, just a sane hand-glue-by-hand allowance.

NET_FACE_ORDER = ["front", "right", "back", "left"]  # order the net wraps around


def net_layout(pipe: PipeSpec, tab_mm: float = CARDBOARD_TAB_MM) -> dict:
    """
    Pure geometry for the cardboard folded-net layout — kept separate from
    SVG string-building so it's directly unit-testable (see
    tests/test_scale.py's net-layout tests).

    Four faces (front, right, back, left) laid out left to right in a single
    row, each face's width taken from the pipe's own width/depth (square
    cross-section, so front/back use width_mm and left/right use depth_mm —
    this generalizes correctly even if that ever stops being true). A single
    glue/tape seam tab of width `tab_mm` closes the loop after the last
    face (wraps around to meet the front face's inside edge). Below the
    full row, one continuous base-flap strip of height `flap_h` (half the
    narrower of width/depth, a sane fold-in-and-overlap allowance) folds in
    from every face to close the bottom, in place of a separate foot block.

    Returns a dict with:
      face_x: {name: x_offset_mm} — left edge of each face
      face_w: {name: width_mm}
      fold_x: [x, x, x, x] — the 4 vertical fold-line x positions (the last
               one is also the seam boundary, where the face meets the tab)
      seam_x: x position where the glue tab starts (== fold_x[-1])
      seam_tab_mm: the tab's own width
      body_h: height of the 4 side faces (the full pipe length — no
               separate foot block in this layout)
      flap_h: height of the base-flap strip below the faces
      total_width / total_height: the net's full bounding box (mm), not
               counting margins — callers add their own label margin
    """
    w = pipe.width_mm
    d = pipe.depth_mm
    faces = [("front", w), ("right", d), ("back", w), ("left", d)]
    face_x: dict[str, float] = {}
    face_w: dict[str, float] = {}
    fold_x: list[float] = []
    x = 0.0
    for name, fw in faces:
        face_x[name] = x
        face_w[name] = fw
        x += fw
        fold_x.append(x)
    seam_x = x
    total_width = x + tab_mm
    flap_h = min(w, d) * 0.5
    body_h = pipe.total_length_mm
    total_height = body_h + flap_h
    return {
        "face_x": face_x,
        "face_w": face_w,
        "fold_x": fold_x,
        "seam_x": seam_x,
        "seam_tab_mm": tab_mm,
        "body_h": body_h,
        "flap_h": flap_h,
        "total_width": total_width,
        "total_height": total_height,
    }


def pipe_net_svg(
    pipe: PipeSpec,
    engrave: EngraveOptions | None = None,
    tab_mm: float = CARDBOARD_TAB_MM,
) -> str:
    """
    One SVG containing the cardboard-tier folded net for a single pipe:
    front/right/back/left faces in a row (fold lines between them, dashed
    blue/green), one glue/tape seam tab closing the loop, and a base-flap
    strip below the whole row that folds in to close the bottom (replacing
    the separate foot block the rigid-panel layout uses). The foot-label
    (Helmholtz note) and feed-bore/languid-rabbet features that used to
    live on a separate "foot" panel move to the back face's base flap — the
    unfolded face/region that corresponds to "bottom and back" once folded
    — per the task's instruction to keep them on a sensible face rather
    than scattering them across 4 separate rectangles. A mandatory "seal
    the inside" note is always rendered (cardboard is porous regardless of
    how many seams it has — docs/design/03-materials-matrix.md already
    covers this generally; this cross-references it directly on the part
    itself). Stopped pipes still get a separate cap panel drawn alongside
    the net (a cap closes the top, not something a single side-wall net
    can fold to produce).
    """
    engrave = engrave or EngraveOptions()
    layout = net_layout(pipe, tab_mm)
    top_margin = 10.0
    bottom_margin = 14.0  # room for the seal-inside note + joint-style note
    total_width = layout["total_width"] + 20  # spacing if a cap panel follows
    total_height = top_margin + layout["total_height"] + bottom_margin

    svg = [_svg_header(total_width, total_height)]

    # Outer cut outline: one rectangle, cut once around the whole net
    # (the flaps' true outline is stepped in a real box net; cutting one
    # rectangle and folding/trimming the corners by eye is the deliberately
    # simple hand-cut-with-scissors version of this, consistent with the
    # trash tier's tools).
    svg.append(_rect(0, top_margin, layout["total_width"], layout["total_height"]))

    svg.append(_text(2, top_margin - 3,
                      f"{pipe.note_name} ({pipe.midi_note}) — cardboard folded net, ONE seam"))

    # Fold lines between the 4 faces (blue dashed) — NOT joints, since this
    # is one continuous piece; nothing glues here, it just folds.
    for i, fx in enumerate(layout["fold_x"][:-1]):
        svg.append(_line(fx, top_margin, fx, top_margin + layout["body_h"], stroke="blue", dash="2,1"))
    # The last fold line doubles as the seam boundary — mark it distinctly.
    seam_x = layout["seam_x"]
    svg.append(_line(seam_x, top_margin, seam_x, top_margin + layout["total_height"], stroke="green", dash="3,1"))

    # Face name labels.
    for name in NET_FACE_ORDER:
        fx = layout["face_x"][name]
        svg.append(_text(fx + 2, top_margin + 5, name, size=2.6))

    # Front face: mouth cut-up line + windway gap marker (same convention
    # as the rigid-panel layout, just measured against this face's own
    # body_h instead of a separate panel height).
    front_x = layout["face_x"]["front"]
    front_w = layout["face_w"]["front"]
    body_h = layout["body_h"]
    mouth_y = top_margin + body_h - pipe.cutup_mm
    svg.append(_line(front_x, mouth_y, front_x + front_w, mouth_y, stroke="blue", dash="2,1"))
    svg.append(_text(front_x + 1, mouth_y - 1, f"cut-up {pipe.cutup_mm}mm", size=2.2))
    windway_y = top_margin + body_h - 2
    svg.append(_line(front_x, windway_y, front_x + front_w, windway_y, stroke="green", dash="1,1"))
    svg.append(_text(front_x + 1, windway_y + 4, "windway gap — set with shim, see jigs/tuning-jig.md", size=1.8))

    # Back face: full ID (engrave layer 3), unchanged face/concept — this
    # is already "the face that corresponds to back" in the net.
    back_x = layout["face_x"]["back"]
    back_w = layout["face_w"]["back"]
    if engrave.back_id:
        svg.append(_text(back_x + 2, top_margin + body_h / 2,
                          f"{pipe.note_name}  MIDI {pipe.midi_note}  {pipe.frequency_hz} Hz  {pipe.cap_or_open}",
                          size=3.0, stroke="darkgreen"))

    # Base-flap strip: one continuous dashed horizontal fold line under the
    # whole row, then each face's own flap rectangle below it.
    flap_y = top_margin + body_h
    flap_h = layout["flap_h"]
    svg.append(_line(0, flap_y, layout["seam_x"], flap_y, stroke="green", dash="1.5,1"))
    for name in NET_FACE_ORDER:
        fx = layout["face_x"][name]
        fw = layout["face_w"][name]
        svg.append(_rect(fx, flap_y, fw, flap_h, stroke="purple"))
        svg.append(_text(fx + 1, flap_y + flap_h - 1, "fold in + glue/tape", size=1.8))

    # Feed bore + languid-register rabbet + foot-label (Helmholtz note) all
    # move onto the back face's base flap — the unfolded region that
    # corresponds to "bottom and back" once this net is folded, per the
    # task's instruction (replaces the old separate "foot" panel).
    bore = pipe.foot_bore_mm
    bore_x = back_x + back_w / 2 - bore / 2
    bore_y = flap_y + flap_h / 2 - bore / 2
    svg.append(_rect(bore_x, bore_y, bore, bore, stroke="orange"))
    svg.append(_text(back_x + 2, flap_y + flap_h / 2 - bore / 2 - 2, f"feed bore {bore}mm", size=2.0))

    languid_rabbet_h = getattr(pipe, "languid_thickness_mm", 0.0) or 0.0
    if languid_rabbet_h > 0:
        rabbet_y = flap_y + 1.5
        svg.append(_line(back_x, rabbet_y, back_x + back_w, rabbet_y, stroke="green", dash="1.5,1"))
        svg.append(_rect(back_x, rabbet_y, back_w, languid_rabbet_h, stroke="green"))

    if engrave.foot_note:
        dot_label = helmholtz_dot_label(pipe.note_name)
        svg.append(_text(back_x + back_w / 2, flap_y + flap_h + 4, dot_label,
                          size=6, stroke="darkgreen", anchor="middle"))

    # Seam tab: the ONE glued/taped seam that closes the loop — replaces
    # the 4 joint-index-letter marks the rigid-panel layout needs (A/B/C/D
    # for 4 separate joints); a folded net only ever has this one seam.
    tab_w = layout["seam_tab_mm"]
    svg.append(_rect(seam_x, top_margin, tab_w, layout["total_height"], stroke="red"))
    svg.append(_text(seam_x + tab_w / 2, top_margin + body_h / 2,
                      "glue/tape tab — the ONE seam; fold over and glue/tape to the front face's inside edge",
                      size=1.6, anchor="middle"))
    if engrave.joint_marks:
        svg.append(_text(seam_x + 1, top_margin + 4, "S", size=3.0, stroke="brown"))
        svg.append(_text(front_x + 1, top_margin + 4, "S", size=3.0, stroke="brown"))

    # Mandatory cardboard seal-the-inside note — cross-references
    # docs/design/03-materials-matrix.md's air-tightness section, since
    # cardboard is porous regardless of seam count (one seam or four).
    svg.append(_text(2, total_height - 8,
                      "SEAL THE INSIDE before folding: cardboard is porous at any seam count — "
                      "coat the inside face with thinned white glue (1:1 water) or leftover latex "
                      "paint. See docs/design/03-materials-matrix.md \"Air-tightness and bore-size "
                      "notes that apply across every tier.\"",
                      size=2.0, stroke="darkred"))
    svg.append(_text(2, total_height - 2,
                      f"Cardboard folded net: {CARDBOARD_THICKNESS_MM}mm stock, "
                      f"{tab_mm}mm glue tab (rough hand-glue allowance, see svg_export.py comments)",
                      size=2.0))

    if pipe.stopped:
        cap_w = pipe.width_mm + 4
        cap_h = pipe.depth_mm + 4
        cap_x = layout["total_width"] + 10
        svg.append(_rect(cap_x, top_margin, cap_w, cap_h))
        svg.append(_text(cap_x, top_margin - 3, f"{pipe.note_name} ({pipe.midi_note}) — cap"))

    svg.append("</svg>\n")
    return "".join(svg)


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
