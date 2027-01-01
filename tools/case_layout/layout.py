"""
layout.py — case/panel/base layout generator.

Consumes a pipe-scale `pipes.json` (see tools/pipe_scale/cli.py) and computes:

  1. The pipe-bay layout: how wide/deep/tall the rack of pipes needs to be,
     grouped by contiguous stopped/open runs so the known stopped->open
     sounding-length step (docs/progress.md, "Known open questions") is
     represented as a literal step in bay height rather than forcing the
     whole bay up to the tallest pipe's height. This directly implements
     the "design the case bay around the step" option that doc left open.
  2. An optional pressure-box bay placeholder (the pressure-box generator
     itself does not exist yet, see docs/progress.md — dimensions here are
     config-overridable defaults, clearly labeled as a placeholder) plus the
     lid panel that sits over it for serviceable access
     (docs/design/02-build-stages.md stage 6).
  3. Panel dimensions for a simple box case: base, 2 sides, front, back, lid.
  4. A structural span check (plywood-thickness-vs-span, cited in
     docs/design/11-case-and-base-generator.md) flagging any panel that
     needs a center brace before it's trustworthy at that material's tier.
  5. A motor-mount plate, generated only when requested — additive/optional
     per docs/design/00-overview-and-goals.md's non-goals framing, never
     required for the base kit.

Units: millimeters throughout, matching tools/pipe_scale.
No dimension here is copied from any plan set — see docs/research/sources.md.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math


# --- Tunable clearances (engineering judgment, not sourced from any plan) --
# Per docs/design/02-build-stages.md stage 2 ("confirm none touch, confirm
# each lifts out one-handed"), adjacent pipes in the rack must not touch and
# must have room to be lifted straight out.
PIPE_CLEARANCE_MM = 6.0          # gap between adjacent pipe footprints
WALL_CLEARANCE_MM = 12.0         # pipe-to-inner-wall gap (hose loop + lift-out room)
HEADROOM_MM = 15.0               # above the tallest pipe in a bay region, for hose dressing
BASE_THICKNESS_ALLOWANCE = True  # base panel thickness adds to overall case height


# --- Plywood-tier panel thickness defaults ----------------------------------
# docs/design/03-materials-matrix.md: trash = heavy cardboard/foamboard,
# hardware = plywood butt-jointed/screwed, makerspace = laser-cut plywood
# finger-jointed. Thickness values are typical stock for each material, not
# computed — a builder substitutes their actual on-hand stock.
PANEL_THICKNESS_MM = {
    "trash": 4.0,       # double-wall corrugated / 4mm foamboard, laminated per the matrix
    "hardware": 12.0,   # 1/2" plywood, per the matrix's "Base/case panels" row
    "makerspace": 6.0,  # laser-cut plywood, thinner because precision joinery compensates
}

# Span:thickness ratio past which a panel needs a center brace/divider before
# it's trustworthy, adapted from general plywood shelf-span practice (APA
# PDS-2020 design-stiffness data as summarized in the plywood shelf span
# chart cited in docs/design/11-case-and-base-generator.md — a 3/4in/19mm
# panel under a light ~10psf load spans roughly 37in/940mm long-term before
# sag exceeds the common L/240 limit, giving a ~49:1 ratio; we use a more
# conservative 40:1 because the side/front/back case panels here also carry
# point loads from the pipe rack and handle hardware, not just a uniform
# light load). This is explicitly adapted, general-practice guidance, not a
# case-specific engineering calculation — see docs/design/11-...md.
BRACE_SPAN_RATIO_LIMIT = 40.0


@dataclass
class BayRegion:
    """One contiguous run of same-type (stopped or open) pipes in the rack,
    laid out side by side along the case width."""
    stopped: bool
    pipe_names: list[str]
    width_mm: float
    depth_mm: float
    height_mm: float  # tallest effective height of any pipe in this region + headroom


@dataclass
class PipeBayLayout:
    regions: list[BayRegion]
    total_width_mm: float
    max_depth_mm: float
    max_height_mm: float  # tallest region — needed for the side panels' overall height
    height_step_mm: float  # difference between the tallest and shortest region height


@dataclass
class PressureBoxBay:
    """Placeholder footprint for the pressure box (docs/design/02-build-
    stages.md stage 5) — that generator does not exist yet (docs/progress.md),
    so these are config-overridable defaults, not computed from real
    pressure-box geometry. Clearly a placeholder until that stage lands."""
    width_mm: float = 150.0
    depth_mm: float = 120.0
    height_mm: float = 80.0
    is_placeholder: bool = True


@dataclass
class PanelSpec:
    name: str
    width_mm: float
    height_mm: float
    thickness_mm: float
    needs_brace: bool
    brace_reason: str


@dataclass
class CaseFootprint:
    tier: str
    bay: PipeBayLayout
    pressure_box: PressureBoxBay
    case_width_mm: float
    case_depth_mm: float
    case_height_mm: float
    panels: list[PanelSpec]
    motor_mount: "PanelSpec | None" = None


def effective_pipe_height_mm(pipe: dict) -> float:
    """
    The vertical extent a pipe actually needs in the case, accounting for an
    optional bend. tools/pipe_scale doesn't generate bend data yet (see
    docs/progress.md and docs/design/07-bent-pipes-compact-footprint.md), so
    a plain straight pipe's height is just total_length_mm. If a pipe dict
    carries the forward-looking `bend_angle_deg` / `bend_position_mm` fields
    described in that design doc (distance from the foot to the single bend,
    and the bend's angle off vertical), the segment past the bend is folded
    off-axis and only its vertical projection counts toward case height —
    this is the whole point of a 90 degree bend letting a long bass pipe fit
    a short case. A 90 degree bend means the remaining run contributes zero
    extra height (it's now running horizontally).
    """
    total = float(pipe["total_length_mm"])
    bend_deg = float(pipe.get("bend_angle_deg", 0.0) or 0.0)
    bend_pos = float(pipe.get("bend_position_mm", total) or total)
    if bend_deg <= 0.0 or bend_pos >= total:
        return total
    remaining = total - bend_pos
    vertical = bend_pos + remaining * math.cos(math.radians(bend_deg))
    return max(vertical, bend_pos)


def compute_bay_regions(pipes: list[dict]) -> list[BayRegion]:
    """
    Group pipes (already sorted lowest->highest per pipe_scale's
    compute_rank) into contiguous same-stopped-ness runs. This is what turns
    the stopped->open sounding-length jump documented in docs/progress.md's
    "Known open questions" into a literal stepped bay: the stopped run gets
    its own (shorter) height allowance instead of the whole bay being forced
    up to the tallest open pipe.
    """
    if not pipes:
        return []

    regions: list[BayRegion] = []
    current: list[dict] = [pipes[0]]

    def flush(group: list[dict]) -> BayRegion:
        width = sum(p["width_mm"] for p in group) + PIPE_CLEARANCE_MM * (len(group) - 1)
        depth = max(p["depth_mm"] for p in group) + WALL_CLEARANCE_MM
        height = max(effective_pipe_height_mm(p) for p in group) + HEADROOM_MM
        return BayRegion(
            stopped=bool(group[0]["stopped"]),
            pipe_names=[p["note_name"] for p in group],
            width_mm=round(width, 2),
            depth_mm=round(depth, 2),
            height_mm=round(height, 2),
        )

    for p in pipes[1:]:
        if bool(p["stopped"]) == current[-1]["stopped"]:
            current.append(p)
        else:
            regions.append(flush(current))
            current = [p]
    regions.append(flush(current))
    return regions


def compute_pipe_bay(pipes: list[dict]) -> PipeBayLayout:
    regions = compute_bay_regions(pipes)
    if not regions:
        return PipeBayLayout(regions=[], total_width_mm=0.0, max_depth_mm=0.0,
                              max_height_mm=0.0, height_step_mm=0.0)
    total_width = sum(r.width_mm for r in regions) + PIPE_CLEARANCE_MM * (len(regions) - 1)
    max_depth = max(r.depth_mm for r in regions)
    heights = [r.height_mm for r in regions]
    return PipeBayLayout(
        regions=regions,
        total_width_mm=round(total_width, 2),
        max_depth_mm=round(max_depth, 2),
        max_height_mm=round(max(heights), 2),
        height_step_mm=round(max(heights) - min(heights), 2),
    )


def needs_center_brace(span_mm: float, thickness_mm: float) -> tuple[bool, str]:
    """See BRACE_SPAN_RATIO_LIMIT's docstring for the source this ratio is
    adapted from. Returns (needs_brace, human-readable reason)."""
    if thickness_mm <= 0:
        return True, "invalid/zero panel thickness"
    ratio = span_mm / thickness_mm
    if ratio > BRACE_SPAN_RATIO_LIMIT:
        return True, (
            f"span {span_mm:.0f}mm / thickness {thickness_mm:.1f}mm = {ratio:.1f}:1, "
            f"over the {BRACE_SPAN_RATIO_LIMIT:.0f}:1 adapted-from-shelf-span-practice "
            f"limit — add a center brace/divider"
        )
    return False, f"span:thickness {ratio:.1f}:1, within the {BRACE_SPAN_RATIO_LIMIT:.0f}:1 limit"


def compute_case_footprint(
    pipes_json: dict,
    tier: str = "hardware",
    pressure_box: PressureBoxBay | None = None,
    include_motor_mount: bool = False,
    panel_thickness_mm: float | None = None,
) -> CaseFootprint:
    """
    Build the full case footprint + panel list from a pipe_scale pipes.json
    dict (see tools/pipe_scale/cli.py's output). tier selects the default
    panel thickness (docs/design/03-materials-matrix.md); pass
    panel_thickness_mm to override with a builder's actual on-hand stock.
    """
    pipes = pipes_json["pipes"]
    bay = compute_pipe_bay(pipes)
    pbox = pressure_box or PressureBoxBay()
    thickness = panel_thickness_mm if panel_thickness_mm is not None else PANEL_THICKNESS_MM.get(tier, 12.0)

    # Case plan lays the pipe bay and the pressure-box bay side by side along
    # width, sharing the same depth/height envelope (the taller/deeper of
    # the two sets the shared dimension, per "never a fixed assumed size"
    # in docs/design/02-build-stages.md stage 13).
    case_width = bay.total_width_mm + pbox.width_mm + PIPE_CLEARANCE_MM
    case_depth = max(bay.max_depth_mm, pbox.depth_mm) + 2 * thickness
    case_height = max(bay.max_height_mm, pbox.height_mm) + 2 * thickness

    panels: list[PanelSpec] = []

    def add_panel(name: str, w: float, h: float):
        brace, reason = needs_center_brace(max(w, h), thickness)
        panels.append(PanelSpec(name=name, width_mm=round(w, 2), height_mm=round(h, 2),
                                 thickness_mm=thickness, needs_brace=brace, brace_reason=reason))

    add_panel("base", case_width, case_depth)
    add_panel("side_left", case_depth, case_height)
    add_panel("side_right", case_depth, case_height)
    add_panel("front", case_width, case_height)
    add_panel("back", case_width, case_height)
    # Lid covers only the pressure-box bay section, per docs/design/02-
    # build-stages.md stage 6 ("removable, with a clear inspection window")
    # — the pipe bay itself is serviced through the pipe rack, not the lid.
    add_panel("pressure_box_lid", pbox.width_mm, pbox.depth_mm)

    motor_mount_panel = None
    if include_motor_mount:
        # docs/design/02-build-stages.md stage 15 + 03-materials-matrix.md's
        # "Motor mount (optional)" row. Sized as a simple plate bolted beside
        # the crankshaft end of the case — generic footprint, not matched to
        # any specific motor's bolt pattern (that's a per-motor drill-out
        # step the builder does against the physical motor, per the matrix).
        mw, mh = 100.0, 80.0
        brace, reason = needs_center_brace(max(mw, mh), thickness)
        motor_mount_panel = PanelSpec(
            name="motor_mount_plate_OPTIONAL", width_mm=mw, height_mm=mh,
            thickness_mm=thickness, needs_brace=brace, brace_reason=reason,
        )

    return CaseFootprint(
        tier=tier, bay=bay, pressure_box=pbox,
        case_width_mm=round(case_width, 2), case_depth_mm=round(case_depth, 2),
        case_height_mm=round(case_height, 2), panels=panels, motor_mount=motor_mount_panel,
    )


# --- Dry-fit verification (docs/design/02-build-stages.md stage 13's test) -

def verify_square(diagonal_a_mm: float, diagonal_b_mm: float, tolerance_mm: float = 2.0) -> tuple[bool, str]:
    """A rectangular case is square iff its two corner-to-corner diagonals
    are equal (standard carpentry square-check, not invented here). Measure
    both diagonals of the assembled base/front frame dry-fit before gluing;
    equal within tolerance_mm means square."""
    diff = abs(diagonal_a_mm - diagonal_b_mm)
    ok = diff <= tolerance_mm
    return ok, f"diagonal difference {diff:.2f}mm ({'within' if ok else 'over'} {tolerance_mm:.1f}mm tolerance)"


def verify_pipe_bay_fits_all(pipes: list[dict], bay: PipeBayLayout) -> list[str]:
    """Dry-fit check: does every generated pipe actually fit the bay region
    it was assigned to? Returns a list of failure strings (empty = pass)."""
    failures: list[str] = []
    region_by_name: dict[str, BayRegion] = {}
    for region in bay.regions:
        for name in region.pipe_names:
            region_by_name[name] = region

    for p in pipes:
        region = region_by_name.get(p["note_name"])
        if region is None:
            failures.append(f"{p['note_name']}: not assigned to any bay region")
            continue
        if p["depth_mm"] + WALL_CLEARANCE_MM > region.depth_mm + 1e-6:
            failures.append(
                f"{p['note_name']}: depth {p['depth_mm']}mm+clearance exceeds "
                f"region depth {region.depth_mm}mm"
            )
        height = effective_pipe_height_mm(p)
        if height + HEADROOM_MM > region.height_mm + 1e-6:
            failures.append(
                f"{p['note_name']}: effective height {height:.1f}mm+headroom exceeds "
                f"region height {region.height_mm}mm"
            )
    return failures
