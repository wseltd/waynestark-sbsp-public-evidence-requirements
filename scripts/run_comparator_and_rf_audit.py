#!/usr/bin/env python3
"""Reproducible exploratory comparator, RF-diffraction, penumbra/storage, and reader-reuse audit.

This script is intentionally separate from the frozen baseline requirements-map
pipeline (`src/sbsp_closure/public_evidence/run.py`) and uses only the Python
standard library. It produces `results/comparators/comparator_and_rf_coupling_audit.json`:

1. Reconciled external comparator benchmark:
   - Frazer-Nash (2022) ESA CBA Table 3-1 (1.44 GW, 2,064.2 t, 2-sun CASSIOPeiA)
   - NASA OTPS (2024) Report ID 20230018600 RD1 (5,852 t) and RD2 (10,000 t)
   - Thales Alenia Space ESA SOLARIS (2023) summary transcribed in DESNZ (2026) Table 1
2. Coupled RF diffraction check (Goubau parameter tau, uniform Airy and 10 dB
   Gaussian-taper Fraunhofer encircled power) at 2.45 GHz and 5.8 GHz for both
   equatorial zenith and UK 51.5 deg N slant geometry.
3. Exact uniform-solar-disc penumbral occultation integral and closed annual
   energy-storage balance with finite round-trip efficiency (0.75 to 1.00) plus
   explicit year-length convention reconciliation (8,760 vs 8,765.81 vs 8,766 h).
4. Physical-to-projected area ratios (helical array and conical reflectors) and
   end-of-life (EOL) degradation sensitivity.
5. Reader-reuse worked examples via the existing `sbsp_closure.public_evidence`
   interface: (a) 2026 target at custom 900 m diameter; (b) custom external
   `ArchitectureTarget` for NASA OTPS (2024) RD1; (c) fail-closed unsupported checks.

All calculations here are exploratory post-hoc verification checks and are not
described as preregistered.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

from sbsp_closure.public_evidence.closure_map import (  # noqa: E402
    assert_no_cell_area_mass_term,
    legacy_closure_map,
    space_solar_2026_map,
)
from sbsp_closure.public_evidence.provenance import (  # noqa: E402
    Provenance,
    PublicValue,
    TechnologyClass,
)
from sbsp_closure.public_evidence.targets import (  # noqa: E402
    ArchitectureTarget,
    assert_single_revision,
    legacy_target,
    rf_aperture_area_m2,
    space_solar_2026_target,
)


def _bessel_j0(x: float) -> float:
    """Power-series J0(x), accurate to <1e-15 for |x| <= 15."""
    half_x_sq = 0.25 * x * x
    term = 1.0
    total = 1.0
    for k in range(1, 45):
        term *= -half_x_sq / (k * k)
        total += term
        if abs(term) < 1e-16 * max(1.0, abs(total)):
            break
    return total


def _bessel_j1(x: float) -> float:
    """Power-series J1(x), accurate to <1e-15 for |x| <= 15."""
    half_x = 0.5 * x
    half_x_sq = half_x * half_x
    term = half_x
    total = term
    for k in range(1, 45):
        term *= -half_x_sq / (k * (k + 1))
        total += term
        if abs(term) < 1e-16 * max(1.0, abs(total)):
            break
    return total


def _trapz(ys: list[float], xs: list[float]) -> float:
    return sum(0.5 * (ys[i] + ys[i + 1]) * (xs[i + 1] - xs[i]) for i in range(len(xs) - 1))


def goubau_efficiencies(dt_m: float, dr_perp_m: float, freq_ghz: float, range_m: float) -> dict:
    """Compute Goubau parameter tau and encircled-power beam efficiencies."""
    c_light = 299_792_458.0
    lam = c_light / (freq_ghz * 1e9)
    tau = math.pi * dt_m * dr_perp_m / (4.0 * lam * range_m)
    eta_airy = 1.0 - _bessel_j0(2.0 * tau) ** 2 - _bessel_j1(2.0 * tau) ** 2
    eta_gauss_opt = 1.0 - math.exp(-(tau**2))

    # 10 dB power edge-tapered circular Gaussian aperture: E(u) = exp(-alpha * u^2)
    alpha = 0.5 * math.log(10.0)
    n_u = 200
    us = [i / n_u for i in range(n_u + 1)]
    eu = [math.exp(-alpha * u * u) for u in us]
    p_total = _trapz([e * e * u for e, u in zip(eu, us)], us)

    n_v = 160
    v_max = 2.0 * tau
    vs = [v_max * i / n_v for i in range(n_v + 1)]
    fv_sq_v = []
    for v in vs:
        integrand = [e * _bessel_j0(v * u) * u for e, u in zip(eu, us)]
        fv = _trapz(integrand, us)
        fv_sq_v.append(fv * fv * v)
    p_cap = _trapz(fv_sq_v, vs)
    eta_10db = min(1.0, p_cap / p_total)

    return {
        "Dt_m": dt_m,
        "Dr_perp_m": dr_perp_m,
        "freq_GHz": freq_ghz,
        "R_km": range_m / 1e3,
        "tau": tau,
        "eta_beam_uniform_airy": eta_airy,
        "eta_beam_10db_gaussian": eta_10db,
        "eta_beam_opt_gaussian_bound": eta_gauss_opt,
    }


def compute_rf_coupling() -> dict:
    r_e = 6_378_137.0
    r_geo = 42_164_169.0
    lat = math.radians(51.5)
    dx = r_geo - r_e * math.cos(lat)
    dz = -r_e * math.sin(lat)
    r_uk = math.hypot(dx, dz)
    sin_el = (dx * math.cos(lat) + dz * math.sin(lat)) / r_uk
    el_deg = math.degrees(math.asin(sin_el))
    r_zenith = r_geo - r_e

    legacy_major_proj = 13_000.0 * sin_el
    legacy_eq_d = math.sqrt(6_700.0 * legacy_major_proj)
    dr_uk_circle_eq = 6_700.0 * math.sqrt(sin_el)

    lam_58 = 299_792_458.0 / 5.8e9
    return {
        "uk_51p5N_geometry": {
            "slant_range_km": r_uk / 1e3,
            "elevation_deg": el_deg,
            "sin_el": sin_el,
            "legacy_13km_foreshortened_m": legacy_major_proj,
            "legacy_equiv_beam_normal_D_m": legacy_eq_d,
            "modern_6p7km_ground_circle_equiv_D_m": dr_uk_circle_eq,
        },
        "legacy_2p45GHz": {
            "uk_1600m": goubau_efficiencies(1600.0, legacy_eq_d, 2.45, r_uk),
            "uk_1700m": goubau_efficiencies(1700.0, legacy_eq_d, 2.45, r_uk),
            "zenith_1700m": goubau_efficiencies(1700.0, 6700.0, 2.45, r_zenith),
        },
        "modern_5p8GHz_zenith_6700m": [
            goubau_efficiencies(d, 6700.0, 5.8, r_zenith)
            for d in (500.0, 750.0, 1000.0, 1250.0, 1500.0, 1700.0)
        ],
        "modern_5p8GHz_uk_groundcircle_6700m": [
            goubau_efficiencies(d, dr_uk_circle_eq, 5.8, r_uk)
            for d in (500.0, 750.0, 1000.0, 1250.0, 1500.0, 1700.0)
        ],
        "required_Dt_5p8GHz_for_tau1p65_m": {
            "zenith_6700m": 1.65 * 4.0 * lam_58 * r_zenith / (math.pi * 6700.0),
            "uk_ground_circle_6700m": 1.65 * 4.0 * lam_58 * r_uk / (math.pi * dr_uk_circle_eq),
        },
    }


def _circle_overlap_fraction(sep: float, r_sun: float, r_earth: float) -> float:
    if sep >= r_sun + r_earth:
        return 0.0
    if sep + r_sun <= r_earth:
        return 1.0
    if sep + r_earth <= r_sun:
        return (r_earth / r_sun) ** 2
    d = sep
    p1 = r_sun * r_sun * math.acos((d * d + r_sun * r_sun - r_earth * r_earth) / (2.0 * d * r_sun))
    p2 = r_earth * r_earth * math.acos((d * d + r_earth * r_earth - r_sun * r_sun) / (2.0 * d * r_earth))
    p3 = 0.5 * math.sqrt(
        max(0.0, (-d + r_sun + r_earth) * (d + r_sun - r_earth) * (d - r_sun + r_earth) * (d + r_sun + r_earth))
    )
    return (p1 + p2 - p3) / (math.pi * r_sun * r_sun)


def compute_penumbra_and_storage() -> dict:
    r_e = 6378.137
    r_geo = 42164.169
    alpha_sun = math.radians(0.26667)
    eps = math.radians(23.4393)
    rho_earth = math.asin(r_e / r_geo)
    theta_u_tan = math.asin(r_e / r_geo - math.tan(alpha_sun))
    theta_p_disc = rho_earth + alpha_sun

    def integrate_orbit(inc_deg: float, raan_deg: float) -> dict:
        inc = math.radians(inc_deg)
        raan = math.radians(raan_deg)
        nx = math.sin(raan) * math.sin(inc)
        ny = -math.cos(raan) * math.sin(inc)
        nz = math.cos(inc)
        n_l = 3600
        u_sum = 0.0
        eff_sum = 0.0
        max_eff_min = 0.0
        for i in range(n_l):
            lam = 2.0 * math.pi * i / n_l
            sb = math.cos(lam) * nx + math.cos(eps) * math.sin(lam) * ny + math.sin(eps) * math.sin(lam) * nz
            sb = max(-1.0, min(1.0, sb))
            cb = math.sqrt(max(0.0, 1.0 - sb * sb))
            beta = math.asin(sb)
            if abs(beta) < theta_u_tan:
                u_sum += math.acos(max(-1.0, min(1.0, math.cos(theta_u_tan) / cb))) / math.pi
            if abs(beta) < theta_p_disc:
                phi_max = math.acos(max(-1.0, min(1.0, math.cos(theta_p_disc) / cb)))
                n_p = 120
                phis = [phi_max * j / n_p for j in range(n_p + 1)]
                occs = [
                    _circle_overlap_fraction(
                        math.acos(max(-1.0, min(1.0, cb * math.cos(phi)))), alpha_sun, rho_earth
                    )
                    for phi in phis
                ]
                floss = _trapz(occs, phis) / math.pi
                eff_sum += floss
                if floss * 1440.0 > max_eff_min:
                    max_eff_min = floss * 1440.0
        f_u = u_sum / n_l
        f_eff = eff_sum / n_l
        return {
            "umbra_frac_tan": f_u,
            "umbra_h_tropical": f_u * 365.2422 * 24.0,
            "umbra_h_8760": f_u * 8760.0,
            "effective_penumbra_loss_frac": f_eff,
            "effective_penumbra_loss_h_tropical": f_eff * 365.2422 * 24.0,
            "effective_penumbra_loss_h_8760": f_eff * 8760.0,
            "max_effective_loss_min": max_eff_min,
        }

    geo = integrate_orbit(0.0, 0.0)
    glp77 = integrate_orbit(7.7, 0.0)
    glp87 = integrate_orbit(8.7, 0.0)

    t_yr = 8760.0
    t_out_repo = 77.16249211131121
    t_perm = 0.003 * t_yr
    t_illum = t_yr - t_out_repo
    t_short = t_out_repo - t_perm
    t_eff = geo["effective_penumbra_loss_h_8760"]

    storage_balance = {}
    for eta_rt in (1.00, 0.90, 0.85, 0.80, 0.75):
        storage_balance[f"eta_rt_{int(eta_rt * 100)}pct"] = {
            "A2_uplift_pct_umbra": ((t_short / eta_rt) / t_illum) * 100.0,
            "A2_charging_input_GWh_at_2GW": 2.0 * t_short / eta_rt,
            "A2_storage_loss_GWh_at_2GW": 2.0 * t_short * (1.0 / eta_rt - 1.0),
            "A3_uplift_pct_umbra": ((t_out_repo / eta_rt) / t_illum) * 100.0,
            "A2_uplift_pct_penumbra_8760": (((t_eff - t_perm) / eta_rt) / (t_yr - t_eff)) * 100.0,
        }

    return {
        "equatorial_GEO": geo,
        "GLP_i7p7_Omega0": glp77,
        "GLP_i8p7_Omega0": glp87,
        "year_length_reconciliation": {
            "tropical_year_h": 365.2422 * 24.0,
            "julian_year_h": 8766.0,
            "non_leap_year_h": 8760.0,
            "availability_py_illum_frac_mixed_8760": 1.0 - t_out_repo / 8760.0,
            "capacity_factor_closure_json_illum_frac_8766": 1.0 - t_out_repo / 8766.0,
            "dimensionless_orbit_illum_frac": 1.0 - geo["umbra_frac_tan"],
            "umbra_hours_delta_tropical_vs_8760": t_out_repo - geo["umbra_h_8760"],
        },
        "storage_energy_balance_2GW": storage_balance,
    }


def compute_comparators_and_geometry() -> dict:
    # Physical-to-projected area ratios
    r_h, c_h = 0.5, 1.0 / math.pi
    a_helicoid = math.pi * (r_h * math.sqrt(r_h * r_h + c_h * c_h) + c_h * c_h * math.asinh(r_h / c_h))
    helicoid_ratio = a_helicoid / (2.0 / math.pi)

    # EOL degradation sensitivity for legacy baseline (1,700 m, sigma_RF=0.05, sigma_refl=0.005, f_unres=0)
    a_cap = 8.2784e6
    p_pv_dc = a_cap * 1365.0 * 0.799 * 0.394
    m_rf = 0.05 * math.pi * 850.0 * 850.0
    eol = {}
    for deg in (0.0, 0.15, 0.20):
        a_c = a_cap / (1.0 - deg)
        allow = 2_000_000.0 - 0.005 * a_c - m_rf
        eol[f"deg_{int(deg * 100)}pct"] = {
            "capture_area_km2": a_c / 1e6,
            "pv_allowance_t": allow / 1e3,
            "panel_areal_kg_m2": allow / (a_c / 4.0),
            "req_bol_pv_dc_kW_kg": (p_pv_dc / (1.0 - deg)) / allow / 1e3,
        }

    rd1_eta = 0.35 * 0.90 * 0.70 * 0.90 * 0.98 * 0.95 * 0.78 * 0.90
    rd1_inc = 11.473e6 * 1367.5 / 1e6
    rd1_peak = rd1_inc * rd1_eta
    rd1_avg = rd1_peak * 0.997
    rd2_inc = 19.0e6 * 1367.5 / 1e6
    rd2_peak = rd2_inc * rd1_eta
    rd2_avg = rd2_peak * 0.60

    return {
        "geometry_area_ratios": {
            "helicoid_surface_to_projected_H_eq_D": helicoid_ratio,
            "planar_45deg_mirror_ratio": math.sqrt(2.0),
            "sssc_dual_mirror_min_ratio": math.sqrt(2.0) * 1.25,
        },
        "legacy_eol_degradation_sensitivity": eol,
        "external_comparators": {
            "FN2022_Table3_1_CASSIOPeiA_2sun": {
                "source": "Frazer-Nash Consultancy (2022) ESA CBA Report 014843-101, Table 3-1, pp. 20-21 & 45",
                "sha256": "745f62e8b1aa4827138ea8464eb17cc3dd11fd9a00fef9ecba2aff8256f3c3a1",
                "delivered_grid_MW": 1440.0,
                "total_mass_t": 2064.2,
                "subsystems_t": {
                    "PV": 1349.2,
                    "Reflector": 158.6,
                    "WPT_RF": 358.4,
                    "Thrusters": 2.1,
                    "Comms_Control": 9.5,
                    "Structure": 186.4,
                },
                "grid_specific_power_kW_kg": 1440.0 / 2064.2,
                "listed_non_pv_refl_rf_fraction": (2.1 + 9.5 + 186.4) / 2064.2,
                "rf_areal_mass_over_2km_circle_kg_m2": 358_400.0 / (math.pi * 1000.0 * 1000.0),
                "load_factor_range_sec3225": [0.95, 0.985],
            },
            "NASA_OTPS_2024_RD1": {
                "source": "Rodgers et al. (2024), NASA OTPS Report ID 20230018600, Tables 4, 6, 7, 9",
                "sha256": "60ecde4628d6f4057ace4e853d3f429165d5642ff9e3028a9fa4fad2a64745a4",
                "delivered_peak_MW": rd1_peak,
                "delivered_avg_MW_at_0p997_CF": rd1_avg,
                "total_mass_t": 5852.0,
                "non_power_mass_share": 0.50,
                "grid_specific_power_peak_kW_kg": rd1_peak / 5852.0,
                "grid_specific_power_avg_kW_kg": rd1_avg / 5852.0,
                "pv_dc_per_power_mass_kW_kg": (rd1_inc * 0.35) / (0.50 * 5852.0),
                "whole_sat_areal_mass_kg_m2": 5_852_000.0 / 11.473e6,
                "stated_capacity_factor": 0.997,
            },
            "NASA_OTPS_2024_RD2": {
                "source": "Rodgers et al. (2024), NASA OTPS Report ID 20230018600, Tables 4, 6, 7, 9",
                "delivered_peak_MW": rd2_peak,
                "delivered_avg_MW_at_0p60_CF": rd2_avg,
                "total_mass_t": 10000.0,
                "non_power_mass_share": 0.50,
                "grid_specific_power_peak_kW_kg": rd2_peak / 10000.0,
                "grid_specific_power_avg_kW_kg": rd2_avg / 10000.0,
                "whole_sat_areal_mass_kg_m2": 10_000_000.0 / 19.0e6,
            },
            "TAS_ESA_SOLARIS_2023": {
                "source": "Thales Alenia Space (2023) ESA SOLARIS Pre-Phase A, summary transcribed in DESNZ (2026) Table 1, p. 12 (full ESA Nebula PDF unretrieved here)",
                "delivered_peak_MW": 1000.0,
                "grid_specific_power_kW_kg": 0.15,
                "implied_mass_t": 1000.0 / 0.15,
                "whole_sat_areal_mass_kg_m2_at_1365": (1000.0 / 0.15 * 1e3) / (8.5e9 / 1365.0),
            },
        },
    }


def run_reader_reuse_demonstration() -> dict:
    m26_t = space_solar_2026_target()
    m26_900 = space_solar_2026_map(m26_t, diameters_m=(900.0,))
    r1 = [r for r in m26_900.rows if r["rf_areal_mass_kg_per_m2"] == 1.0 and r["unresolved_fraction"] == 0.0][0]
    r2 = [r for r in m26_900.rows if r["rf_areal_mass_kg_per_m2"] == 2.0 and r["unresolved_fraction"] == 0.0][0]

    rd1_target = ArchitectureTarget(
        revision_id="NASA_OTPS_2024_RD1",
        label="NASA OTPS (2024) RD1 Innovative Heliostat Swarm",
        source_date="2024-01-11",
        values={
            "incident_solar_power_w": PublicValue("incident_solar_power_w", 11.473e6 * 1367.5, "W", Provenance.DIRECT_SOURCE_VALUE, TechnologyClass.FUTURE_MODELLED, "NASA_OTPS_2024", "Table 6 p.41"),
            "photovoltaic_efficiency": PublicValue("photovoltaic_efficiency", 0.35, "1", Provenance.DIRECT_SOURCE_VALUE, TechnologyClass.FUTURE_MODELLED, "NASA_OTPS_2024", "Table 6 p.42"),
            "dc_to_rf_and_antenna_efficiency": PublicValue("dc_to_rf_and_antenna_efficiency", 0.90 * 0.70 * 0.90, "1", Provenance.DERIVED_FROM_DIRECT_VALUES, TechnologyClass.FUTURE_MODELLED, "NASA_OTPS_2024", "Table 6 p.42"),
            "atmospheric_transmission": PublicValue("atmospheric_transmission", 0.98, "1", Provenance.DIRECT_SOURCE_VALUE, TechnologyClass.FUTURE_MODELLED, "NASA_OTPS_2024", "Table 6 p.42"),
            "rectenna_collection_efficiency": PublicValue("rectenna_collection_efficiency", 0.95 * 0.78, "1", Provenance.DERIVED_FROM_DIRECT_VALUES, TechnologyClass.FUTURE_MODELLED, "NASA_OTPS_2024", "Tables 6-7 p.42"),
            "conversion_and_delivery_efficiency": PublicValue("conversion_and_delivery_efficiency", 0.90, "1", Provenance.DIRECT_SOURCE_VALUE, TechnologyClass.FUTURE_MODELLED, "NASA_OTPS_2024", "Table 7 p.42"),
            "implied_platform_mass_kg": PublicValue("implied_platform_mass_kg", 5_852_000.0, "kg", Provenance.DIRECT_SOURCE_VALUE, TechnologyClass.FUTURE_MODELLED, "NASA_OTPS_2024", "Table 9 p.44"),
            "capture_area_m2": PublicValue("capture_area_m2", 11_473_000.0, "m^2", Provenance.DIRECT_SOURCE_VALUE, TechnologyClass.FUTURE_MODELLED, "NASA_OTPS_2024", "Table 6 p.41"),
            "rectenna_diameter_m": PublicValue("rectenna_diameter_m", 6_000.0, "m", Provenance.DIRECT_SOURCE_VALUE, TechnologyClass.FUTURE_MODELLED, "NASA_OTPS_2024", "Table 7 p.42"),
            "frequency_hz": PublicValue("frequency_hz", 2.45e9, "Hz", Provenance.DIRECT_SOURCE_VALUE, TechnologyClass.FUTURE_MODELLED, "NASA_OTPS_2024", "Table 6 p.42"),
        },
    )
    rd1_map = space_solar_2026_map(rd1_target, diameters_m=(1600.0, 1800.0))
    rd1_f50_05 = [r for r in rd1_map.rows if r["transmitter_diameter_m"] == 1600.0 and r["unresolved_fraction"] == 0.5 and r["rf_areal_mass_kg_per_m2"] == 0.5][0]
    rd1_f50_10 = [r for r in rd1_map.rows if r["transmitter_diameter_m"] == 1600.0 and r["unresolved_fraction"] == 0.5 and r["rf_areal_mass_kg_per_m2"] == 1.0][0]
    rd1_f50_20 = [r for r in rd1_map.rows if r["transmitter_diameter_m"] == 1600.0 and r["unresolved_fraction"] == 0.5 and r["rf_areal_mass_kg_per_m2"] == 2.0][0]

    leg_t = legacy_target()
    unsupported = {}
    for name, fn in [
        (
            "cross_revision_mix",
            lambda: assert_single_revision(
                leg_t.get("frequency_hz"), m26_t.get("frequency_hz"), purpose="reuse_check"
            ),
        ),
        ("undeclared_key_borrow", lambda: m26_t.get("optical_efficiency")),
        ("require_unresolved_2026_diameter", lambda: m26_t.require("transmitter_diameter_m", "reuse_check")),
        ("require_conflicting_legacy_diameter", lambda: leg_t.require("transmitter_diameter_m", "reuse_check")),
        ("numeric_value_on_unresolved", lambda: PublicValue("x", 100.0, "kg", Provenance.UNRESOLVED, None, "test", "p.1")),
        ("nonpositive_diameter", lambda: rf_aperture_area_m2(0.0)),
        ("cell_area_mass_basis_trap", lambda: assert_no_cell_area_mass_term(legacy_closure_map(leg_t, transmitter_diameter_m=1700.0), 10_000.0)),
    ]:
        try:
            fn()
            unsupported[name] = "UNEXPECTED_SUCCESS"
        except Exception as exc:
            unsupported[name] = type(exc).__name__

    return {
        "worked_example_2026_900m": {
            "row_count": len(m26_900.rows),
            "f0_sigmaRF1_allowance_t": r1["hcpv_and_remainder_allowance_kg"] / 1e3,
            "f0_sigmaRF1_req_kW_kg": r1["required_hcpv_specific_power_w_per_kg"] / 1e3,
            "f0_sigmaRF2_allowance_t": r2["hcpv_and_remainder_allowance_kg"] / 1e3,
            "f0_sigmaRF2_req_is_nan": math.isnan(r2["required_hcpv_specific_power_w_per_kg"]),
        },
        "second_case_NASA_OTPS_2024_RD1": {
            "influenced_development": False,
            "delivered_peak_GW": rd1_map.delivered_w / 1e9,
            "pv_dc_GW": rd1_map.photovoltaic_dc_w / 1e9,
            "zero_deduction_floor_kW_kg": (rd1_map.photovoltaic_dc_w / rd1_map.mass_target_kg) / 1e3,
            "D1600_f50_rf05_allowance_t": rd1_f50_05["hcpv_and_remainder_allowance_kg"] / 1e3,
            "D1600_f50_rf05_req_kW_kg": rd1_f50_05["required_hcpv_specific_power_w_per_kg"] / 1e3,
            "D1600_f50_rf10_allowance_t": rd1_f50_10["hcpv_and_remainder_allowance_kg"] / 1e3,
            "D1600_f50_rf10_req_kW_kg": rd1_f50_10["required_hcpv_specific_power_w_per_kg"] / 1e3,
            "D1600_f50_rf20_allowance_t": rd1_f50_20["hcpv_and_remainder_allowance_kg"] / 1e3,
            "D1600_f50_rf20_req_is_nan": math.isnan(rd1_f50_20["required_hcpv_specific_power_w_per_kg"]),
            "api_usability_note": (
                "space_solar_2026_map() accepts arbitrary ArchitectureTarget instances and custom diameters_m, "
                "but retains hardcoded mass_target_label='MANUFACTURER_CLAIM_DERIVED_MASS_TARGET' and fixed "
                "RF/unresolved grids."
            ),
        },
        "unsupported_case_exceptions": unsupported,
    }


def main() -> int:
    payload = {
        "schema": "sbsp-exploratory-comparator-rf-audit/1",
        "status_note": "Exploratory post-hoc comparator, RF-diffraction, penumbra/storage, and reader-reuse verification record; frozen baseline artifacts in results/public_evidence/ remain untouched.",
        "rf_coupling": compute_rf_coupling(),
        "penumbra_and_storage": compute_penumbra_and_storage(),
        "comparators_and_geometry": compute_comparators_and_geometry(),
        "reader_reuse": run_reader_reuse_demonstration(),
    }
    out_path = REPO / "results/comparators/comparator_and_rf_coupling_audit.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"[OK] wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
