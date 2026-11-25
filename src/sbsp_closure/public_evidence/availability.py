"""Availability, eclipse, storage scenarios and ground mass.

The claim this module refuses to resolve
------------------------------------------
A 99.7 per cent availability figure has been attached to the legacy
architecture.  **Its denominator is ambiguous**, and the ambiguity is not
pedantic: it changes whether the figure is achievable at all.

From this project's own independent eclipse result -- 77.16 hours of full
umbra a year, with a longest single umbra of 67.45 minutes -- the geometric
availability of a satellite with no storage is

    1 - 77.1625 / 8760 = 0.99119

which is **below** 0.997.  So on a whole-year denominator the claim requires
storage; on a denominator that excludes eclipse it requires none and describes
something else entirely.  The examined public records do not establish which is
meant, so this module reports :data:`AVAILABILITY_STATUS` and enumerates the
readings rather than selecting one.

Ground mass is a product, not a number
----------------------------------------
Every previous single-valued rectenna mass in this project is replaced by

    M_rectenna = sigma_rectenna * A_rectenna

swept over a declared areal-mass range.  The examined public records do not
establish a rectenna bill of materials, so no single ground mass may be quoted.
The legacy ellipse and the 2026 circle are kept apart: they differ by a factor
of 1.94 in area for a factor of 3.08 in delivered power.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

__all__ = [
    "AVAILABILITY_STATUS",
    "ECLIPSE_CONTACT_HOURS_ANGULAR_DISC",
    "ECLIPSE_CONTACT_HOURS_TAN",
    "ECLIPSE_MAX_CONTACT_MINUTES_ANGULAR_DISC",
    "ECLIPSE_MAX_CONTACT_MINUTES_TAN",
    "ECLIPSE_MAX_UMBRA_MINUTES",
    "ECLIPSE_MAX_UMBRA_MINUTES_ANGULAR_DISC",
    "ECLIPSE_UMBRA_HOURS_ANGULAR_DISC",
    "ECLIPSE_UMBRA_HOURS_PER_YEAR",
    "AvailabilityReading",
    "GroundMassCase",
    "InclinedGeosynchronousEclipse",
    "StorageScenario",
    "availability_readings",
    "ground_mass_cases",
    "inclined_geosynchronous_eclipse_summary",
    "integrate_circular_geo_eclipse",
    "storage_scenarios",
]

#: How the 99.7 per cent figure is recorded.  Not a value.
AVAILABILITY_STATUS = "AMBIGUOUS_DENOMINATOR"

#: Equatorial GEO eclipse benchmark using the tan(alpha_sun) shadow-cone radius
#: theta_pm = arcsin(R_E/r +- tan(alpha_sun)).
#: Source: results/eclipse/capacity_factor_closure.json, keys
#: eclipse.annual_outage_hours_umbral and eclipse.longest_pass_minutes_umbral.
ECLIPSE_UMBRA_HOURS_PER_YEAR = 77.16249211131121
ECLIPSE_MAX_UMBRA_MINUTES = 67.44640970304111
ECLIPSE_CONTACT_HOURS_TAN = 87.54931393165441
ECLIPSE_MAX_CONTACT_MINUTES_TAN = 71.76284830400992

#: Apparent angular-disc shadow boundary comparison:
#: theta_pm_ang = arcsin(R_E/r) +- alpha_sun.
#: The ~0.056 h/yr model-form delta exceeds Simpson quadrature error (<5e-5 h)
#: by more than 1,000x and is reported alongside the primary benchmark.
ECLIPSE_UMBRA_HOURS_ANGULAR_DISC = 77.218529
ECLIPSE_MAX_UMBRA_MINUTES_ANGULAR_DISC = 67.470491
ECLIPSE_CONTACT_HOURS_ANGULAR_DISC = 87.485576
ECLIPSE_MAX_CONTACT_MINUTES_ANGULAR_DISC = 71.737211

_HOURS_PER_YEAR = 8760.0
_R_EARTH_KM = 6378.137
_R_GEO_KM = 42164.169
_ALPHA_SUN_DEG = 0.26667
_OBLIQUITY_DEG = 23.4393
_TROPICAL_YEAR_DAYS = 365.2422


def integrate_circular_geo_eclipse(
    *,
    inclination_deg: float = 0.0,
    ascending_node_deg: float = 0.0,
    boundary_mode: str = "tan",
    include_penumbra: bool = False,
    n_panels: int = 4000,
) -> tuple[float, float, float]:
    """Integrate annual eclipse hours and max pass duration for circular GEO/GSO.

    Returns ``(annual_hours, max_pass_minutes, ecliptic_inclination_psi_deg)``.
    For equatorial GEO, ``inclination_deg = 0`` gives ``psi = 23.4393 deg``.
    For a frozen Geosynchronous Laplace Plane (GLP) tilted toward the ecliptic
    (``ascending_node_deg = 0``, ``inclination_deg`` in 7.7-8.7 deg), the orbit
    lies closer to the ecliptic (``psi = obliquity - inclination``), increasing
    annual umbral hours relative to equatorial GEO.
    """
    sign = 1 if include_penumbra else -1
    alpha = math.radians(_ALPHA_SUN_DEG)
    eps = math.radians(_OBLIQUITY_DEG)
    inc = math.radians(inclination_deg)
    om = math.radians(ascending_node_deg)
    if boundary_mode == "tan":
        rho = (_R_EARTH_KM + sign * _R_GEO_KM * math.tan(alpha)) / _R_GEO_KM
        theta0 = math.asin(rho)
    elif boundary_mode == "angular_disc":
        theta0 = math.asin(_R_EARTH_KM / _R_GEO_KM) + sign * alpha
        rho = math.sin(theta0)
    else:
        raise ValueError(f"unsupported boundary_mode {boundary_mode!r}")

    ny = -math.sin(inc) * math.cos(om)
    nz = math.cos(inc)
    cos_psi = max(-1.0, min(1.0, ny * (-math.sin(eps)) + nz * math.cos(eps)))
    psi = math.acos(cos_psi)
    sin_psi = math.sin(psi)

    if rho >= sin_psi:
        def _f_full(lam: float) -> float:
            cosb = math.sqrt(max(0.0, 1.0 - (sin_psi * math.sin(lam)) ** 2))
            return math.acos(min(1.0, math.sqrt(1.0 - rho * rho) / cosb))

        h = (math.pi / 2.0) / n_panels
        s = _f_full(0.0) + _f_full(math.pi / 2.0) + sum(
            (4 if i % 2 else 2) * _f_full(i * h) for i in range(1, n_panels)
        )
    else:
        lim = math.asin(rho / sin_psi)

        def _f_part(t: float) -> float:
            if t == math.pi / 2.0:
                return 0.0
            lam = lim * math.sin(t)
            cosb = math.sqrt(max(0.0, 1.0 - (sin_psi * math.sin(lam)) ** 2))
            ha = math.acos(min(1.0, math.sqrt(1.0 - rho * rho) / cosb))
            return ha * lim * math.cos(t)

        h = (math.pi / 2.0) / n_panels
        s = _f_part(0.0) + _f_part(math.pi / 2.0) + sum(
            (4 if i % 2 else 2) * _f_part(i * h) for i in range(1, n_panels)
        )

    annual_h = 48.0 * _TROPICAL_YEAR_DAYS / (math.pi**2) * s * h / 3.0
    max_min = 1440.0 * theta0 / math.pi
    return annual_h, max_min, math.degrees(psi)


@dataclass(frozen=True, slots=True)
class InclinedGeosynchronousEclipse:
    """Circular inclined geosynchronous eclipse benchmark entry (e.g. GLP)."""

    label: str
    inclination_deg: float
    ascending_node_deg: float
    ecliptic_inclination_psi_deg: float
    umbra_hours_tan: float
    umbra_hours_angular_disc: float
    illuminated_fraction_tan: float


def inclined_geosynchronous_eclipse_summary() -> tuple[InclinedGeosynchronousEclipse, ...]:
    """Evaluate equatorial GEO and Cash (2019) GLP inclinations (7.7-8.7 deg)."""
    specs = (
        ("equatorial_GEO_i0", 0.0, 0.0),
        ("GLP_frozen_node_i7p7", 7.7, 0.0),
        ("GLP_frozen_node_i8p7", 8.7, 0.0),
        ("inclined_opposite_node_i7p7", 7.7, 180.0),
        ("inclined_opposite_node_i8p7", 8.7, 180.0),
    )
    rows: list[InclinedGeosynchronousEclipse] = []
    for label, inc, om in specs:
        h_tan, _, psi = integrate_circular_geo_eclipse(
            inclination_deg=inc, ascending_node_deg=om, boundary_mode="tan"
        )
        h_ang, _, _ = integrate_circular_geo_eclipse(
            inclination_deg=inc, ascending_node_deg=om, boundary_mode="angular_disc"
        )
        rows.append(
            InclinedGeosynchronousEclipse(
                label=label,
                inclination_deg=inc,
                ascending_node_deg=om,
                ecliptic_inclination_psi_deg=psi,
                umbra_hours_tan=h_tan,
                umbra_hours_angular_disc=h_ang,
                illuminated_fraction_tan=1.0 - h_tan / _HOURS_PER_YEAR,
            )
        )
    return tuple(rows)

#: Installed rectenna areal masses swept, kg/m^2.  Declared range, no source.
_RECTENNA_AREAL_MASSES: tuple[float, ...] = (0.1, 0.5, 1.0, 2.0, 3.0)

#: The two ground geometries, kept strictly apart.
LEGACY_RECTENNA_SEMI_AXES_M: tuple[float, float] = (6700.0 / 2.0, 13000.0 / 2.0)
SPACE_SOLAR_2026_RECTENNA_DIAMETER_M = 6700.0


def legacy_rectenna_area_m2() -> float:
    """Area of the legacy 6.7 km x 13 km ellipse."""
    a, b = LEGACY_RECTENNA_SEMI_AXES_M
    return math.pi * a * b


def space_solar_2026_rectenna_area_m2() -> float:
    """Area of the 2026 6.7 km circle."""
    return math.pi / 4.0 * SPACE_SOLAR_2026_RECTENNA_DIAMETER_M**2


@dataclass(frozen=True, slots=True)
class AvailabilityReading:
    """One reading of the 99.7 per cent claim, with what it would require."""

    key: str
    denominator: str
    interpretation: str
    implied_outage_hours_per_year: float | None
    requires_storage: bool
    storage_delivery_hours: float | None
    is_achievable_without_storage: bool
    note: str
    required_lossless_generation_uplift_pct: float | None = None
    annual_energy_deficit_gwh_at_2gw: float | None = None


def availability_readings(claimed_availability: float = 0.997) -> tuple[AvailabilityReading, ...]:
    """Enumerate the readings of a claimed availability against the eclipse result.

    Args:
        claimed_availability: The published figure, as a fraction in ``(0, 1]``.

    Returns:
        One reading per interpretation.  None is selected: the denominator is
        not public, and choosing one would decide the claim by assumption.
    """
    if not (0.0 < claimed_availability <= 1.0):
        raise ValueError("claimed_availability must lie in (0, 1]")

    outage = (1.0 - claimed_availability) * _HOURS_PER_YEAR
    illum_h = _HOURS_PER_YEAR - ECLIPSE_UMBRA_HOURS_PER_YEAR
    geometric = illum_h / _HOURS_PER_YEAR
    a1_achievable = claimed_availability <= geometric
    shortfall = max(0.0, ECLIPSE_UMBRA_HOURS_PER_YEAR - outage)
    a2_needs_storage = shortfall > 0.0
    uplift_a2_pct = 100.0 * shortfall / illum_h if a2_needs_storage else 0.0
    uplift_a3_pct = 100.0 * ECLIPSE_UMBRA_HOURS_PER_YEAR / illum_h
    pct_label = f"{100.0 * claimed_availability:g} per cent"

    if a1_achievable:
        a1_note = (
            f"ACHIEVABLE without storage under equatorial GEO benchmark. Full umbra is "
            f"{ECLIPSE_UMBRA_HOURS_PER_YEAR:.2f} h/yr, giving geometric ceiling "
            f"{geometric:.5f} >= {claimed_availability:.5f}."
        )
    else:
        a1_note = (
            f"NOT ACHIEVABLE under equatorial GEO benchmark. Full umbra alone is "
            f"{ECLIPSE_UMBRA_HOURS_PER_YEAR:.2f} h/yr, so the geometric ceiling is "
            f"{geometric:.5f}, below the claimed {claimed_availability:.3f}. "
            "The reading is arithmetically excluded."
        )

    if a2_needs_storage:
        a2_note = (
            f"Requires storage discharge for {shortfall:.2f} h/yr ({2.0 * shortfall:.3f} "
            f"GWh/yr at 2 GW). Time-shifting storage alone cannot generate net annual "
            f"energy: even with lossless storage, average illuminated-period generation "
            f"must exceed rated delivery by at least +{uplift_a2_pct:.3f}% (or external "
            f"charging must supply the deficit); round-trip and penumbral losses raise "
            f"this uplift further. Because permitted annual outage ({outage:.2f} h/yr) "
            f"may be distributed across eclipses, single-maximum-pass energy is not a "
            f"universal installed-capacity lower bound for A2. Storage location and mass "
            f"are UNRESOLVED."
        )
    else:
        a2_note = (
            f"No storage or generation uplift is required under equatorial GEO benchmark "
            f"because claimed availability {claimed_availability:.5f} <= geometric ceiling "
            f"{geometric:.5f} (shortfall 0.00 h/yr)."
        )

    return (
        AvailabilityReading(
            key="A1_whole_year_no_storage",
            denominator="all 8,760 hours",
            interpretation=f"{pct_label} of the whole year, with no energy storage",
            implied_outage_hours_per_year=outage,
            requires_storage=False,
            storage_delivery_hours=None,
            is_achievable_without_storage=a1_achievable,
            required_lossless_generation_uplift_pct=0.0 if a1_achievable else None,
            annual_energy_deficit_gwh_at_2gw=0.0 if a1_achievable else None,
            note=a1_note,
        ),
        AvailabilityReading(
            key="A2_whole_year_storage_covers_shortfall",
            denominator="all 8,760 hours",
            interpretation=(
                f"{pct_label} of the whole year, storage plus generation headroom "
                "or external charging covering the shortfall"
            ),
            implied_outage_hours_per_year=outage,
            requires_storage=a2_needs_storage,
            storage_delivery_hours=shortfall,
            is_achievable_without_storage=not a2_needs_storage,
            required_lossless_generation_uplift_pct=uplift_a2_pct,
            annual_energy_deficit_gwh_at_2gw=2.0 * shortfall,
            note=a2_note,
        ),
        AvailabilityReading(
            key="A3_whole_year_storage_covers_all_eclipse",
            denominator="all 8,760 hours",
            interpretation=(
                f"storage plus generation headroom or external charging covers every eclipse; "
                f"{pct_label} then describes other outages"
            ),
            implied_outage_hours_per_year=outage,
            requires_storage=True,
            storage_delivery_hours=ECLIPSE_UMBRA_HOURS_PER_YEAR,
            is_achievable_without_storage=False,
            required_lossless_generation_uplift_pct=uplift_a3_pct,
            annual_energy_deficit_gwh_at_2gw=2.0 * ECLIPSE_UMBRA_HOURS_PER_YEAR,
            note=(
                f"Requires storage discharge for the full {ECLIPSE_UMBRA_HOURS_PER_YEAR:.2f} "
                f"h/yr of umbra ({2.0 * ECLIPSE_UMBRA_HOURS_PER_YEAR:.3f} GWh/yr at 2 GW). "
                f"Under the operational assumption that rated delivery continues across all "
                f"illuminated hours without diverting permitted non-eclipse outages "
                f"({outage:.2f} h/yr) to storage charging, lossless illuminated-period "
                f"generation must exceed rated delivery by at least +{uplift_a3_pct:.3f}% "
                f"(higher with round-trip and penumbral losses) or external charging must "
                f"supply the deficit; diverting permitted non-eclipse outages to charging "
                f"can lower the required uplift toward A2's annual energy-balance floor. "
                f"Storage location and mass are UNRESOLVED."
            ),
        ),
        AvailabilityReading(
            key="A4_denominator_excludes_eclipse",
            denominator=f"{_HOURS_PER_YEAR - ECLIPSE_UMBRA_HOURS_PER_YEAR:.0f} non-eclipse hours",
            interpretation=f"{pct_label} of non-eclipse time; eclipse is outside the metric",
            implied_outage_hours_per_year=(1.0 - claimed_availability)
            * (_HOURS_PER_YEAR - ECLIPSE_UMBRA_HOURS_PER_YEAR),
            requires_storage=False,
            storage_delivery_hours=None,
            is_achievable_without_storage=True,
            required_lossless_generation_uplift_pct=0.0,
            annual_energy_deficit_gwh_at_2gw=0.0,
            note=(
                "Achievable with no storage, but the figure then says nothing about "
                "delivery during eclipse and is not comparable with a grid capacity factor."
            ),
        ),
    )


@dataclass(frozen=True, slots=True)
class StorageScenario:
    """Energy a storage system would have to deliver, under one reading.

    Energy only.  **No mass and no location.**  Both depend on a technology and
    a siting decision that no public source states, and inventing either would
    convert a conditional into a claim.
    """

    reading_key: str
    delivered_power_w: float
    single_eclipse_energy_j: float
    single_eclipse_energy_gwh: float
    annual_energy_j: float
    annual_energy_gwh: float
    note: str
    is_universal_capacity_lower_bound_for_reading: bool = True


def storage_scenarios(
    delivered_power_w: float, *, claimed_availability: float = 0.997
) -> tuple[StorageScenario, ...]:
    """Energy requirements for each reading that needs storage.

    Args:
        delivered_power_w: Power the system must keep delivering.
        claimed_availability: Target availability fraction in ``(0, 1]``.

    Returns:
        One scenario per storage-requiring reading with positive annual energy.
    """
    if delivered_power_w <= 0.0:
        raise ValueError("delivered power must be positive")
    single_j = delivered_power_w * ECLIPSE_MAX_UMBRA_MINUTES * 60.0
    out: list[StorageScenario] = []
    for reading in availability_readings(claimed_availability):
        if (
            not reading.requires_storage
            or reading.storage_delivery_hours is None
            or reading.storage_delivery_hours <= 0.0
        ):
            continue
        annual_j = delivered_power_w * reading.storage_delivery_hours * 3600.0
        is_a2 = reading.key == "A2_whole_year_storage_covers_shortfall"
        if is_a2:
            note = (
                "Single-eclipse energy applies strictly to uninterrupted delivery throughout "
                "a single maximum umbral pass (67.4464 min); it is NOT a universal "
                "installed-capacity lower bound for reading A2 because permitted annual "
                "outages may be distributed across eclipses. Annual discharge energy is an "
                "idealised lower bound (omits penumbral losses, round-trip charging uplift, "
                "depth-of-discharge limits, and reserves). Storage mass and location are "
                "UNRESOLVED and are not estimated here."
            )
        else:
            note = (
                "Idealised discharge-energy lower bound for uninterrupted delivery "
                "throughout every umbral eclipse (omits penumbral losses, round-trip "
                "charging uplift, depth-of-discharge limits, and reserves). Storage mass "
                "and location are UNRESOLVED and are not estimated here."
            )
        out.append(
            StorageScenario(
                reading_key=reading.key,
                delivered_power_w=delivered_power_w,
                single_eclipse_energy_j=single_j,
                single_eclipse_energy_gwh=single_j / 3.6e12,
                annual_energy_j=annual_j,
                annual_energy_gwh=annual_j / 3.6e12,
                note=note,
                is_universal_capacity_lower_bound_for_reading=not is_a2,
            )
        )
    return tuple(out)


@dataclass(frozen=True, slots=True)
class GroundMassCase:
    """One point of the ground-mass sensitivity, for one geometry."""

    revision_id: str
    geometry: str
    area_m2: float
    areal_mass_kg_per_m2: float
    ground_mass_kg: float
    delivered_power_w: float
    mean_ground_power_density_w_per_m2: float


def ground_mass_cases() -> tuple[GroundMassCase, ...]:
    """Sweep ground mass over the declared areal-mass range, both geometries.

    The two geometries are never combined and never averaged.  A single ground
    mass figure is not reportable from public data, and this function exists to
    make that unavoidable.
    """
    legacy_area = legacy_rectenna_area_m2()
    modern_area = space_solar_2026_rectenna_area_m2()
    cases: list[GroundMassCase] = []
    for sigma in _RECTENNA_AREAL_MASSES:
        cases.append(
            GroundMassCase(
                revision_id="REV_2023_CASSIOPEIA_4SUN_LEGACY",
                geometry="ellipse 6.7 km x 13 km",
                area_m2=legacy_area,
                areal_mass_kg_per_m2=sigma,
                ground_mass_kg=sigma * legacy_area,
                delivered_power_w=2.0e9,
                mean_ground_power_density_w_per_m2=2.0e9 / legacy_area,
            )
        )
        cases.append(
            GroundMassCase(
                revision_id="REV_2026_SPACE_SOLAR_650",
                geometry="circle 6.7 km diameter",
                area_m2=modern_area,
                areal_mass_kg_per_m2=sigma,
                ground_mass_kg=sigma * modern_area,
                delivered_power_w=6.5e8,
                mean_ground_power_density_w_per_m2=6.5e8 / modern_area,
            )
        )
    return tuple(cases)
