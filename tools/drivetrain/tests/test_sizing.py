"""Tests for sizing.py — run with: python3 tests/test_sizing.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from drivetrain.sizing import (
    rpm_to_rad_s, rad_s_to_rpm,
    cents_from_speed_coefficient, speed_coefficient_from_cents,
    required_flywheel_inertia, flywheel_mass_for_inertia, flywheel_stored_energy_j,
    flywheel_rim_speed_m_s, flywheel_hoop_stress_pa,
    crankshaft_diameter_for_torque, shaft_shear_stress_pa,
    gear_ratio_for_target_rpm, worm_wheel_teeth_for_ratio, pulley_driven_diameter,
    clutch_torque_capacity_nm, clutch_required_normal_force_n,
    DrivetrainConfig, compute_drivetrain,
)

FAILURES = []


def check(name, cond):
    if not cond:
        FAILURES.append(name)
        print(f"FAIL: {name}")
    else:
        print(f"ok:   {name}")


# --- angular speed round-trip -----------------------------------------------
check("rpm<->rad/s round trip", abs(rad_s_to_rpm(rpm_to_rad_s(60.0)) - 60.0) < 1e-9)
check("60rpm == 2*pi rad/s", abs(rpm_to_rad_s(60.0) - 2 * math.pi) < 1e-9)

# --- cents <-> Cs ------------------------------------------------------------
check("zero Cs -> zero cents", abs(cents_from_speed_coefficient(0.0)) < 1e-9)
check("zero cents -> zero Cs", abs(speed_coefficient_from_cents(0.0)) < 1e-9)
check("cents increases monotonically with Cs",
      cents_from_speed_coefficient(0.02) < cents_from_speed_coefficient(0.05))
check("cents<->Cs round trip",
      abs(speed_coefficient_from_cents(cents_from_speed_coefficient(0.03)) - 0.03) < 1e-9)
# Known relationship: a full-octave speed swing (Cs=2, max=2x mean... not
# physically realistic but a clean check) should be 1200 cents exactly
# for the one-sided doubling case: cents_from_speed_coefficient(2) should
# equal 1200*log2(2) = 1200.
check("Cs=2 -> exactly 1200 cents (one octave)",
      abs(cents_from_speed_coefficient(2.0) - 1200.0) < 1e-9)

# --- flywheel sizing ---------------------------------------------------------
I = required_flywheel_inertia(energy_fluctuation_j=10.0, mean_omega_rad_s=6.0, cs=0.02)
check("required inertia positive", I > 0)
check("tighter Cs needs more inertia",
      required_flywheel_inertia(10.0, 6.0, 0.01) > required_flywheel_inertia(10.0, 6.0, 0.02))
check("more energy fluctuation needs more inertia",
      required_flywheel_inertia(20.0, 6.0, 0.02) > required_flywheel_inertia(10.0, 6.0, 0.02))
check("higher mean speed needs less inertia (omega^2 in denominator)",
      required_flywheel_inertia(10.0, 12.0, 0.02) < required_flywheel_inertia(10.0, 6.0, 0.02))

disc_mass = flywheel_mass_for_inertia(I, radius_m=0.1, style="disc")
rim_mass = flywheel_mass_for_inertia(I, radius_m=0.1, style="rim")
check("rim-style flywheel needs exactly half the mass of a solid disc for the same inertia/radius",
      abs(rim_mass - disc_mass / 2.0) < 1e-9)
check("doubling radius quarters the disc mass needed for the same inertia",
      abs(flywheel_mass_for_inertia(I, 0.2, "disc") - flywheel_mass_for_inertia(I, 0.1, "disc") / 4.0) < 1e-9)

E = flywheel_stored_energy_j(I, 6.0)
check("stored energy matches 0.5*I*omega^2", abs(E - 0.5 * I * 6.0 ** 2) < 1e-9)

v = flywheel_rim_speed_m_s(omega_rad_s=10.0, radius_m=0.1)
check("rim speed = omega*r", abs(v - 1.0) < 1e-9)
sigma = flywheel_hoop_stress_pa(density_kg_m3=7850.0, rim_speed_m_s=v)
check("hoop stress = rho*v^2", abs(sigma - 7850.0 * 1.0) < 1e-6)

# --- crankshaft torsion sizing -----------------------------------------------
d = crankshaft_diameter_for_torque(torque_nm=5.0, allow_shear_pa=40e6, safety_factor=3.0)
check("crankshaft diameter positive and plausible (mm-to-cm range)", 0.002 < d < 0.05)
check("shear stress at computed diameter matches allowable (sanity check)",
      abs(shaft_shear_stress_pa(5.0, d) - 40e6 / 3.0) / (40e6 / 3.0) < 1e-6)
check("more torque needs a larger diameter",
      crankshaft_diameter_for_torque(10.0, 40e6, 3.0) > d)
check("weaker material (lower allowable shear) needs a larger diameter",
      crankshaft_diameter_for_torque(5.0, 20e6, 3.0) > d)
# d scales with (allow_shear)^(-1/3): halving allowable stress should scale
# diameter by 2^(1/3).
d_half_stress = crankshaft_diameter_for_torque(5.0, 20e6, 3.0)
check("diameter scales with allow_shear^(-1/3)", abs(d_half_stress / d - 2.0 ** (1.0 / 3.0)) < 1e-6)

# --- gear/pulley ratios -------------------------------------------------------
ratio = gear_ratio_for_target_rpm(driver_rpm=60.0, driven_rpm=4.0)
check("gear ratio = driver/driven", abs(ratio - 15.0) < 1e-9)
check("worm wheel teeth scale with ratio*starts", worm_wheel_teeth_for_ratio(15.0, 1) == 15)
check("worm wheel teeth scale with starts", worm_wheel_teeth_for_ratio(15.0, 2) == 30)
driven_d = pulley_driven_diameter(driver_diameter_m=0.02, ratio=3.0)
check("pulley driven diameter = driver_diameter * ratio", abs(driven_d - 0.06) < 1e-9)

# --- clutch --------------------------------------------------------------------
force = clutch_required_normal_force_n(target_torque_nm=1.0, mu=0.35, mean_radius_m=0.03,
                                        friction_surfaces=1, safety_factor=1.5)
cap = clutch_torque_capacity_nm(force, mu=0.35, mean_radius_m=0.03, friction_surfaces=1)
check("clutch torque capacity at least meets the (un-safety-factored) target torque",
      cap >= 1.0 - 1e-9)
check("clutch capacity matches target*safety_factor", abs(cap - 1.0 * 1.5) < 1e-6)
check("more friction surfaces need less force for the same torque",
      clutch_required_normal_force_n(1.0, 0.35, 0.03, 2, 1.5) < force)

# --- end-to-end compute_drivetrain -------------------------------------------
spec = compute_drivetrain(DrivetrainConfig())
check("compute_drivetrain returns a positive flywheel mass", spec.flywheel_mass_kg > 0)
check("compute_drivetrain returns a positive crankshaft diameter", spec.crankshaft_diameter_mm > 0)
check("compute_drivetrain returns a gear ratio > 1 (reduction, crank faster than barrel)",
      spec.gear_ratio > 1.0)
check("compute_drivetrain's crank rpm mean matches config midpoint",
      abs(spec.crank_rpm_mean - 60.0) < 1e-6)  # default cfg: (40+80)/2

tighter_cfg = DrivetrainConfig(target_cents_wobble=2.0)
looser_cfg = DrivetrainConfig(target_cents_wobble=20.0)
tighter_spec = compute_drivetrain(tighter_cfg)
looser_spec = compute_drivetrain(looser_cfg)
check("a tighter pitch-wobble tolerance requires more flywheel inertia",
      tighter_spec.required_flywheel_inertia_kg_m2 > looser_spec.required_flywheel_inertia_kg_m2)

if FAILURES:
    print(f"\n{len(FAILURES)} test(s) FAILED: {FAILURES}")
    raise SystemExit(1)
print(f"\nAll tests passed.")
