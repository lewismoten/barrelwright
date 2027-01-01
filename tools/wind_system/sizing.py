"""
sizing.py — bellows displacement and reservoir volume sizing.

Implements the "can it sound a chord" sizing problem described in
docs/research/03-wind-system-bellows-reservoir.md. Every formula here is
first-principles fluid dynamics (Bernoulli jet velocity through the pipe's
own windway opening, a capacitor-style buffer model for the reservoir) or a
documented public pipe-organ-wind reference (the weighted-top static
pressure relationship, the reservoir resonance formula) — nothing here is
derived from a paid/proprietary plan set, per docs/research/sources.md.

Reuses `tools/pipe_scale/scale.py`'s PipeSpec fields directly (mouth_width_mm,
windway_gap_mm, foot_bore_mm) rather than inventing a second bore model, so a
change to the pipe scaling automatically flows through to wind sizing.

Units: SI internally (m, m^3, s, Pa, kg). mm/liter convenience wrappers are
provided for output/reporting, since the rest of the repo works in mm and
mm water column.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # allow `from pipe_scale import ...`

from pipe_scale.scale import PipeSpec, ScaleConfig, compute_rank  # noqa: E402

# --- Physical constants -----------------------------------------------------

AIR_DENSITY_KG_M3 = 1.2  # ~20C, dry air, sea level — standard value
MM_WC_TO_PA = 9.80665  # 1mm water column = rho_water * g * 1mm = 1000 * 9.80665 * 0.001 Pa

# --- Documented engineering assumptions (NOT sourced constants — flagged) ---
# These fill gaps the research doc leaves as "a builder's choice" (crank
# speed, feeder count, safety margins). Each is a clearly labeled assumption,
# overridable by the caller, not a value taken from any plan set.

DEFAULT_CRANK_RPM = 60.0
# ~1 revolution/second — a commonly cited comfortable hand-crank speed for
# small barrel/crank organs in public builder-forum commentary (not a single
# authoritative source; treated as a reasonable starting assumption, tune to
# taste once a real crank exists). Exposed as a parameter everywhere below so
# a builder/tester can rerun sizing at their own measured cranking cadence.

DEFAULT_FEEDER_COUNT = 2
# Per docs/research/03-wind-system-bellows-reservoir.md: "Feeder bellows
# (crank-driven, usually a pair alternating so one is always delivering)."
# Two alternating feeders, 180 degrees out of phase, is the documented
# default pattern, not an invented number.

BELLOWS_FLOW_MARGIN = 1.15
# 15% over the bare physics requirement — accounts for real pumping
# inefficiency (leakage, valve lag, incomplete stroke fill) that a bare
# displacement calc doesn't model. An explicit engineering margin, not a
# measured figure.

RESERVOIR_BUFFER_MARGIN = 1.3
# 30% over the bare buffer-time requirement so a reservoir doesn't run to
# empty right at the edge of its travel under worst-case draw — same kind of
# explicit safety margin used elsewhere in this repo (see voicing_margin in
# pipe_scale/scale.py).

DEFAULT_BELLOWS_STROKE_HEIGHT_MM = 60.0
# Assumed top-board throw (how far the hinged top board rises/falls per
# stroke) used only to convert a required *volume* into a *board area* for
# the cut-file layout — a practical hand-scale choice (a cuckoo-clock-to-
# church-organ-sized wedge bellows' throw is commonly in the 40-100mm range
# across the sources in docs/research/03-...md), not a measured constant.

DEFAULT_RESERVOIR_WORKING_HEIGHT_MM = 150.0
# Assumed reservoir lid travel depth used the same way, to turn a volume
# into a footprint. Independently adjustable per build.


def mm_wc_to_pa(pressure_mm_wc: float) -> float:
    return pressure_mm_wc * MM_WC_TO_PA


def jet_velocity_m_s(pressure_mm_wc: float, air_density_kg_m3: float = AIR_DENSITY_KG_M3) -> float:
    """
    Bernoulli jet velocity of air escaping the windway slit under the given
    wind pressure: v = sqrt(2 * deltaP / rho). This is the same physics that
    governs any small-orifice gas flow under a pressure head — textbook
    fluid dynamics, not an organ-specific formula.
    """
    delta_p_pa = mm_wc_to_pa(pressure_mm_wc)
    return math.sqrt(2.0 * delta_p_pa / air_density_kg_m3)


def pipe_flue_area_m2(pipe: PipeSpec) -> float:
    """
    Cross-sectional area of the pipe's own windway opening (the flue slit
    the wind jet passes through to excite the edge/mouth), reusing the
    already-computed mouth_width_mm and windway_gap_mm from
    tools/pipe_scale/scale.py rather than inventing a second bore model.
    """
    area_mm2 = pipe.mouth_width_mm * pipe.windway_gap_mm
    return area_mm2 * 1e-6  # mm^2 -> m^2


def pipe_flow_rate_m3_s(pipe: PipeSpec, pressure_mm_wc: float) -> float:
    """Volumetric flow rate this one pipe draws while sounding, at the given
    wind pressure: flow = jet velocity * flue opening area."""
    return jet_velocity_m_s(pressure_mm_wc) * pipe_flue_area_m2(pipe)


def m3_s_to_lpm(flow_m3_s: float) -> float:
    """m^3/s -> liters/minute, for human-readable reporting."""
    return flow_m3_s * 60_000.0


def select_worst_case_chord(rank: list[PipeSpec], pressure_mm_wc: float,
                             max_simultaneous_notes: int | None) -> list[PipeSpec]:
    """
    Worst case = the N pipes that draw the *most* air sounding together, not
    just any N pipes — per docs/research/03-...md: "including the deepest/
    largest-bore pipes which draw the most air." If max_simultaneous_notes is
    None or >= the full rank, the worst case is simply every pipe (the
    research doc's own stated default: "all stopped bass pipes could in
    principle sound together, so we size for that worst case").
    """
    if max_simultaneous_notes is None or max_simultaneous_notes >= len(rank):
        return list(rank)
    ranked_by_flow = sorted(rank, key=lambda p: pipe_flow_rate_m3_s(p, pressure_mm_wc), reverse=True)
    return ranked_by_flow[:max_simultaneous_notes]


def total_chord_flow_m3_s(pipes: list[PipeSpec], pressure_mm_wc: float) -> float:
    return sum(pipe_flow_rate_m3_s(p, pressure_mm_wc) for p in pipes)


@dataclass
class BellowsSizing:
    total_chord_flow_m3_s: float
    crank_rpm: float
    feeder_count: int
    stroke_period_s: float
    margin: float
    displacement_per_stroke_m3: float
    displacement_per_stroke_liters: float = field(init=False)

    def __post_init__(self):
        self.displacement_per_stroke_liters = self.displacement_per_stroke_m3 * 1000.0


def size_bellows(total_flow_m3_s: float, crank_rpm: float = DEFAULT_CRANK_RPM,
                  feeder_count: int = DEFAULT_FEEDER_COUNT,
                  margin: float = BELLOWS_FLOW_MARGIN) -> BellowsSizing:
    """
    Required displacement per single feeder stroke.

    One full crank revolution = one full pump cycle (per
    docs/research/03-...md's feeder description). With `feeder_count`
    feeders evenly phase-offset across that revolution so their deliveries
    overlap/alternate, the *system* must deliver total_flow_m3_s on average
    across one revolution's period; split evenly across feeder_count
    strokes per revolution, each individual feeder's stroke must displace:

        displacement = (total_flow * revolution_period / feeder_count) * margin

    Show the work: revolution_period_s = 60 / crank_rpm (seconds per
    revolution at the given RPM).
    """
    stroke_period_s = 60.0 / crank_rpm
    displacement_m3 = (total_flow_m3_s * stroke_period_s / feeder_count) * margin
    return BellowsSizing(
        total_chord_flow_m3_s=total_flow_m3_s,
        crank_rpm=crank_rpm,
        feeder_count=feeder_count,
        stroke_period_s=stroke_period_s,
        margin=margin,
        displacement_per_stroke_m3=displacement_m3,
    )


@dataclass
class ReservoirSizing:
    total_chord_flow_m3_s: float
    crank_rpm: float
    feeder_count: int
    gap_seconds: float
    margin: float
    buffer_volume_m3: float
    buffer_volume_liters: float = field(init=False)

    def __post_init__(self):
        self.buffer_volume_liters = self.buffer_volume_m3 * 1000.0


def size_reservoir(total_flow_m3_s: float, crank_rpm: float = DEFAULT_CRANK_RPM,
                    feeder_count: int = DEFAULT_FEEDER_COUNT,
                    margin: float = RESERVOIR_BUFFER_MARGIN) -> ReservoirSizing:
    """
    Required reservoir buffer volume to bridge the worst-case gap between
    successive feeder deliveries without the lid bottoming out (audible
    pressure sag) while all chosen pipes sound at once.

    With `feeder_count` feeders evenly phase-offset across one revolution,
    the longest any single feeder's delivery gap can be is one
    revolution-period / feeder_count (e.g. two feeders 180 degrees apart
    means a gap of half a revolution each). During that gap the reservoir
    alone must supply the chord's full draw:

        buffer_volume = total_flow * gap_seconds * margin

    Show the work: gap_seconds = (60 / crank_rpm) / feeder_count.
    """
    stroke_period_s = 60.0 / crank_rpm
    gap_seconds = stroke_period_s / feeder_count
    buffer_m3 = total_flow_m3_s * gap_seconds * margin
    return ReservoirSizing(
        total_chord_flow_m3_s=total_flow_m3_s,
        crank_rpm=crank_rpm,
        feeder_count=feeder_count,
        gap_seconds=gap_seconds,
        margin=margin,
        buffer_volume_m3=buffer_m3,
    )


def reservoir_resonance_hz(reservoir_height_mm: float, pressure_mm_wc: float) -> float:
    """
    f_res = 1882 / sqrt(h * p) — the documented weighted-reservoir resonant
    frequency formula (Craftsman Pipe Organs / A.J. Taylor, Institute of
    Acoustics, per docs/research/sources.md), h in mm, p in mm w.c. Used
    purely as a sanity check: the result should stay clear of this organ's
    own pipe fundamentals or a struck chord can audibly "pump."
    """
    return 1882.0 / math.sqrt(reservoir_height_mm * pressure_mm_wc)


def weighted_top_load_kg(area_m2: float, pressure_mm_wc: float) -> float:
    """
    W ~= 5.2 * A * P (W = lbs, A = ft^2, P = inches w.c.) is the documented
    static weighted-reservoir-top estimate (docs/research/03-...md). Reworked
    into SI here for direct use with this project's mm/m^2 values: the
    underlying physics is simply weight = pressure * area (hydrostatic
    balance), so in SI: W(N) = pressure_pa * area_m2, converted to kg via
    standard gravity so it reads as a buildable mass.
    """
    pressure_pa = mm_wc_to_pa(pressure_mm_wc)
    force_n = pressure_pa * area_m2
    return force_n / 9.80665


@dataclass
class WindSizingReport:
    pressure_mm_wc: float
    max_simultaneous_notes: int | None
    pipe_count: int
    chord_pipe_count: int
    chord_notes: list[int]
    per_pipe_flow_lpm: list[dict]
    total_chord_flow_m3_s: float
    total_chord_flow_lpm: float
    bellows: BellowsSizing
    reservoir: ReservoirSizing
    resonance_hz_at_working_height: float
    warnings: list[str]


def compute_wind_sizing(
    cfg: dict,
    crank_rpm: float = DEFAULT_CRANK_RPM,
    feeder_count: int = DEFAULT_FEEDER_COUNT,
    reservoir_working_height_mm: float = DEFAULT_RESERVOIR_WORKING_HEIGHT_MM,
) -> WindSizingReport:
    """
    Full sizing pass from an organ config dict (same shape as
    config/examples/*.json): recomputes the pipe rank from cfg["notes"] +
    cfg["scale"] via pipe_scale.scale (never relies on a possibly-stale
    generated pipes.json on disk), then sizes bellows + reservoir for the
    worst-case simultaneous-note chord at cfg["wind"]["pressure_mm_wc"].
    """
    scale_cfg = ScaleConfig.from_dict(cfg["scale"])
    rank = compute_rank(cfg["notes"], scale_cfg)

    wind_cfg = cfg.get("wind", {})
    pressure_mm_wc = wind_cfg.get("pressure_mm_wc", 30.0)
    max_simultaneous_notes = wind_cfg.get("max_simultaneous_notes")

    chord = select_worst_case_chord(rank, pressure_mm_wc, max_simultaneous_notes)
    total_flow = total_chord_flow_m3_s(chord, pressure_mm_wc)

    per_pipe_flow = [
        {
            "midi_note": p.midi_note,
            "note_name": p.note_name,
            "mouth_width_mm": p.mouth_width_mm,
            "windway_gap_mm": p.windway_gap_mm,
            "flow_lpm": round(m3_s_to_lpm(pipe_flow_rate_m3_s(p, pressure_mm_wc)), 3),
        }
        for p in sorted(chord, key=lambda p: p.midi_note)
    ]

    bellows = size_bellows(total_flow, crank_rpm=crank_rpm, feeder_count=feeder_count)
    reservoir = size_reservoir(total_flow, crank_rpm=crank_rpm, feeder_count=feeder_count)

    resonance = reservoir_resonance_hz(reservoir_working_height_mm, pressure_mm_wc)

    warnings = []
    pipe_freqs = [p.frequency_hz for p in rank]
    near = [f for f in pipe_freqs if abs(f - resonance) / resonance < 0.03]
    if near:
        warnings.append(
            f"Reservoir resonance ({resonance:.1f} Hz at working height "
            f"{reservoir_working_height_mm}mm) is within 3% of pipe frequencies "
            f"{[round(f, 1) for f in near]} — consider changing working height."
        )

    return WindSizingReport(
        pressure_mm_wc=pressure_mm_wc,
        max_simultaneous_notes=max_simultaneous_notes,
        pipe_count=len(rank),
        chord_pipe_count=len(chord),
        chord_notes=sorted(p.midi_note for p in chord),
        per_pipe_flow_lpm=per_pipe_flow,
        total_chord_flow_m3_s=total_flow,
        total_chord_flow_lpm=m3_s_to_lpm(total_flow),
        bellows=bellows,
        reservoir=reservoir,
        resonance_hz_at_working_height=resonance,
        warnings=warnings,
    )
