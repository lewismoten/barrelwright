"""
sizing.py — crank/drivetrain sizing: flywheel inertia & mass, crankshaft
diameter, gear/pulley ratios, clutch torque capacity.

Implements the formulas documented in
docs/research/06-crank-drivetrain-and-speed-regulation.md. Default design:
a flywheel on the crankshaft sized against a coefficient-of-speed-
fluctuation target, feeding a fixed-ratio gear/pulley reduction to the
barrel/roll — the documented mechanism used on real hand-cranked barrel and
street organs (worm-gear + flywheel), not an invented scheme. No dimension
here is copied from any plan set; every number is derived from rotational-
inertia/energy-storage physics and standard torsion-shaft design, with
material/assumption inputs clearly separated from the formulas themselves.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
import math

GRAVITY_M_S2 = 9.80665


# --- Angular speed helpers --------------------------------------------------

def rpm_to_rad_s(rpm: float) -> float:
    return rpm * 2.0 * math.pi / 60.0


def rad_s_to_rpm(omega: float) -> float:
    return omega * 60.0 / (2.0 * math.pi)


# --- Pitch-wobble <-> coefficient-of-speed-fluctuation ----------------------
# See docs/research/06-...md "Connecting pitch-wobble tolerance to an actual
# engineering target". A symmetric speed swing of +/-Cs/2 around the mean
# implies a peak pitch deviation of about 1200*log2(1 + Cs/2) cents.

def cents_from_speed_coefficient(cs: float) -> float:
    if cs < 0:
        raise ValueError("coefficient of speed fluctuation cannot be negative")
    return 1200.0 * math.log2(1.0 + cs / 2.0)


def speed_coefficient_from_cents(cents: float) -> float:
    if cents < 0:
        raise ValueError("cents tolerance cannot be negative")
    return 2.0 * (2.0 ** (cents / 1200.0) - 1.0)


# --- Flywheel sizing ---------------------------------------------------------
# ΔE = I * omega_mean^2 * Cs  =>  I = ΔE / (omega_mean^2 * Cs)
# Solid disc: I = 1/2 m r^2 -> m = 2I/r^2
# Thin rim/hoop (mass concentrated at the rim): I ~= m r^2 -> m = I/r^2

def required_flywheel_inertia(energy_fluctuation_j: float, mean_omega_rad_s: float, cs: float) -> float:
    if mean_omega_rad_s <= 0:
        raise ValueError("mean_omega_rad_s must be > 0")
    if cs <= 0:
        raise ValueError("coefficient of speed fluctuation must be > 0")
    return energy_fluctuation_j / (mean_omega_rad_s ** 2 * cs)


def flywheel_mass_for_inertia(inertia_kg_m2: float, radius_m: float, style: str = "rim") -> float:
    if radius_m <= 0:
        raise ValueError("radius_m must be > 0")
    if style == "disc":
        return 2.0 * inertia_kg_m2 / radius_m ** 2
    if style == "rim":
        return inertia_kg_m2 / radius_m ** 2
    raise ValueError("style must be 'disc' or 'rim'")


def flywheel_stored_energy_j(inertia_kg_m2: float, omega_rad_s: float) -> float:
    return 0.5 * inertia_kg_m2 * omega_rad_s ** 2


def flywheel_rim_speed_m_s(omega_rad_s: float, radius_m: float) -> float:
    return omega_rad_s * radius_m


def flywheel_hoop_stress_pa(density_kg_m3: float, rim_speed_m_s: float) -> float:
    """sigma ~= rho * v^2 — standard thin-rim hoop-stress approximation,
    used only as a sanity check that a scavenged disc isn't spun dangerously
    fast, not a precision burst-speed calculation."""
    return density_kg_m3 * rim_speed_m_s ** 2


# --- Crankshaft sizing (standard torsion design) ----------------------------
# tau = 16*T / (pi * d^3)  =>  d = (16*T*SF / (pi*tau_allow))^(1/3)

def crankshaft_diameter_for_torque(torque_nm: float, allow_shear_pa: float, safety_factor: float = 3.0) -> float:
    if torque_nm <= 0:
        raise ValueError("torque_nm must be > 0")
    if allow_shear_pa <= 0:
        raise ValueError("allow_shear_pa must be > 0")
    if safety_factor <= 0:
        raise ValueError("safety_factor must be > 0")
    return (16.0 * torque_nm * safety_factor / (math.pi * allow_shear_pa)) ** (1.0 / 3.0)


def shaft_shear_stress_pa(torque_nm: float, diameter_m: float) -> float:
    if diameter_m <= 0:
        raise ValueError("diameter_m must be > 0")
    return 16.0 * torque_nm / (math.pi * diameter_m ** 3)


# --- Gear / pulley / worm ratios ---------------------------------------------

def gear_ratio_for_target_rpm(driver_rpm: float, driven_rpm: float) -> float:
    """Reduction ratio (driver:driven) needed to take driver_rpm down to
    driven_rpm. >1 means a reduction (driven turns slower than driver)."""
    if driven_rpm <= 0:
        raise ValueError("driven_rpm must be > 0")
    return driver_rpm / driven_rpm


def worm_wheel_teeth_for_ratio(ratio: float, worm_starts: int = 1) -> int:
    """Teeth needed on a worm wheel to realize a given reduction ratio with
    a worm of the given number of thread starts. ratio = teeth / starts."""
    if ratio <= 0:
        raise ValueError("ratio must be > 0")
    if worm_starts < 1:
        raise ValueError("worm_starts must be >= 1")
    return max(1, round(ratio * worm_starts))


def pulley_driven_diameter(driver_diameter_m: float, ratio: float) -> float:
    """Belt-drive diameter relation (no slip): driven turns slower by the
    same factor its diameter is larger, i.e. driven_diam = driver_diam *
    ratio for a reduction of `ratio`."""
    if driver_diameter_m <= 0 or ratio <= 0:
        raise ValueError("driver_diameter_m and ratio must be > 0")
    return driver_diameter_m * ratio


# --- Clutch (simple friction disc) ------------------------------------------

def clutch_torque_capacity_nm(normal_force_n: float, mu: float, mean_radius_m: float, friction_surfaces: int = 1) -> float:
    """T = n * mu * N * r_mean — uniform-pressure friction-disc clutch
    torque capacity, standard machine-design relation."""
    if normal_force_n < 0 or mu < 0 or mean_radius_m < 0 or friction_surfaces < 1:
        raise ValueError("invalid clutch parameters")
    return friction_surfaces * mu * normal_force_n * mean_radius_m


def clutch_required_normal_force_n(target_torque_nm: float, mu: float, mean_radius_m: float,
                                    friction_surfaces: int = 1, safety_factor: float = 1.5) -> float:
    if mu <= 0 or mean_radius_m <= 0 or friction_surfaces < 1:
        raise ValueError("invalid clutch parameters")
    return target_torque_nm * safety_factor / (friction_surfaces * mu * mean_radius_m)


# --- Top-level config/spec, mirroring tools/pipe_scale's ScaleConfig/PipeSpec shape

@dataclass
class DrivetrainConfig:
    # Human-cranking assumptions (generic ergonomics estimates, not from any
    # plan set — see docs/research/06-...md; tune against a real build).
    crank_rpm_min: float = 40.0
    crank_rpm_max: float = 80.0
    hand_torque_nm: float = 1.5
    torque_fluctuation_fraction: float = 0.2  # +/- swing of hand torque about its mean over one crank revolution

    # Musical tolerance target (translated to Cs internally). 60 cents is a
    # deliberately loose, "moderate variation acceptable" choice (see
    # docs/research/06-...md and docs/design/10-...md): the flywheel-sizing
    # math below shows that tightening this toward precision-machine levels
    # at hand-crank power/speed forces an impractically large or heavy
    # flywheel (mass ~ 1/(Cs*r^2)) — real hand-cranked organs instead accept
    # audible wobble and rely on operator technique, or add a true
    # centrifugal governor (the documented upgrade path) rather than ever
    # more flywheel mass.
    target_cents_wobble: float = 60.0

    # Flywheel.
    flywheel_radius_m: float = 0.18
    flywheel_style: str = "rim"  # "rim" (bicycle-wheel-style) or "disc"
    rim_material_density_kg_m3: float = 7850.0  # steel; override per material tier

    # Crankshaft.
    crank_material_allow_shear_pa: float = 40e6
    crank_safety_factor: float = 3.0

    # Barrel/roll target advance rate and drive-train reduction.
    barrel_target_rpm: float = 4.0
    worm_starts: int = 1

    # Clutch (disengages barrel from crankshaft without stopping cranking).
    clutch_mu: float = 0.35
    clutch_mean_radius_m: float = 0.03
    clutch_friction_surfaces: int = 1
    clutch_safety_factor: float = 1.5

    @classmethod
    def from_dict(cls, d: dict) -> "DrivetrainConfig":
        known = {f: d[f] for f in cls.__dataclass_fields__ if f in d}
        return cls(**known)


@dataclass
class DrivetrainSpec:
    crank_rpm_mean: float
    crank_omega_mean_rad_s: float
    target_cs: float
    energy_fluctuation_j: float
    required_flywheel_inertia_kg_m2: float
    flywheel_mass_kg: float
    flywheel_stored_energy_j: float
    flywheel_rim_speed_m_s: float
    flywheel_hoop_stress_pa: float
    crankshaft_diameter_m: float
    crankshaft_diameter_mm: float
    gear_ratio: float
    worm_wheel_teeth: int
    clutch_required_normal_force_n: float
    clutch_torque_capacity_nm: float


def compute_drivetrain(cfg: DrivetrainConfig) -> DrivetrainSpec:
    crank_rpm_mean = (cfg.crank_rpm_min + cfg.crank_rpm_max) / 2.0
    omega_mean = rpm_to_rad_s(crank_rpm_mean)

    cs = speed_coefficient_from_cents(cfg.target_cents_wobble)

    # Energy fluctuation per crank revolution: the torque swing (a fraction
    # of mean hand torque) acting over one full revolution (2*pi radians).
    energy_fluctuation = cfg.torque_fluctuation_fraction * cfg.hand_torque_nm * 2.0 * math.pi

    inertia = required_flywheel_inertia(energy_fluctuation, omega_mean, cs)
    mass = flywheel_mass_for_inertia(inertia, cfg.flywheel_radius_m, cfg.flywheel_style)
    stored_energy = flywheel_stored_energy_j(inertia, omega_mean)
    rim_speed = flywheel_rim_speed_m_s(omega_mean, cfg.flywheel_radius_m)
    hoop_stress = flywheel_hoop_stress_pa(cfg.rim_material_density_kg_m3, rim_speed)

    crankshaft_d = crankshaft_diameter_for_torque(
        cfg.hand_torque_nm, cfg.crank_material_allow_shear_pa, cfg.crank_safety_factor,
    )

    ratio = gear_ratio_for_target_rpm(crank_rpm_mean, cfg.barrel_target_rpm)
    worm_teeth = worm_wheel_teeth_for_ratio(ratio, cfg.worm_starts)

    clutch_target_torque = cfg.hand_torque_nm / ratio  # torque delivered to the barrel side, post-reduction
    clutch_force = clutch_required_normal_force_n(
        clutch_target_torque, cfg.clutch_mu, cfg.clutch_mean_radius_m,
        cfg.clutch_friction_surfaces, cfg.clutch_safety_factor,
    )
    clutch_capacity = clutch_torque_capacity_nm(
        clutch_force, cfg.clutch_mu, cfg.clutch_mean_radius_m, cfg.clutch_friction_surfaces,
    )

    return DrivetrainSpec(
        crank_rpm_mean=round(crank_rpm_mean, 2),
        crank_omega_mean_rad_s=round(omega_mean, 4),
        target_cs=round(cs, 5),
        energy_fluctuation_j=round(energy_fluctuation, 4),
        required_flywheel_inertia_kg_m2=round(inertia, 6),
        flywheel_mass_kg=round(mass, 3),
        flywheel_stored_energy_j=round(stored_energy, 3),
        flywheel_rim_speed_m_s=round(rim_speed, 3),
        flywheel_hoop_stress_pa=round(hoop_stress, 1),
        crankshaft_diameter_m=round(crankshaft_d, 5),
        crankshaft_diameter_mm=round(crankshaft_d * 1000.0, 2),
        gear_ratio=round(ratio, 3),
        worm_wheel_teeth=worm_teeth,
        clutch_required_normal_force_n=round(clutch_force, 3),
        clutch_torque_capacity_nm=round(clutch_capacity, 3),
    )


def spec_to_dict(spec: DrivetrainSpec) -> dict:
    return asdict(spec)
