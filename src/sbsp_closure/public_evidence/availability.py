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
    "ECLIPSE_MAX_UMBRA_MINUTES",
    "ECLIPSE_UMBRA_HOURS_PER_YEAR",
    "AvailabilityReading",
    "GroundMassCase",
    "StorageScenario",
    "availability_readings",
    "ground_mass_cases",
    "storage_scenarios",
]

#: How the 99.7 per cent figure is recorded.  Not a value.
AVAILABILITY_STATUS = "AMBIGUOUS_DENOMINATOR"

#: This project's own eclipse result, retained across the audit.
#:
#: CORRECTED 12 September 2026. These were hand-rounded to 77.0 and 67.3 while
#: the eclipse module computed 77.162492 h and 67.446410 min for the same
#: geometry, so the repository carried two different umbral durations and the
#: storage energies below were generated from the rounded pair. The computed
#: values are now the single source, and every derived energy follows from one
#: exact duration rather than from a rounded copy of it.
#: Source: results/eclipse/capacity_factor_closure.json, keys
#: eclipse.annual_outage_hours_umbral and eclipse.longest_pass_minutes_umbral.
ECLIPSE_UMBRA_HOURS_PER_YEAR = 77.16249211131121
ECLIPSE_MAX_UMBRA_MINUTES = 67.44640970304111

_HOURS_PER_YEAR = 8760.0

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


def availability_readings(claimed_availability: float = 0.997) -> tuple[AvailabilityReading, ...]:
    """Enumerate the readings of a claimed availability against the eclipse result.

    Args:
        claimed_availability: The published figure, as a fraction.

    Returns:
        One reading per interpretation.  None is selected: the denominator is
        not public, and choosing one would decide the claim by assumption.
    """
    outage = (1.0 - claimed_availability) * _HOURS_PER_YEAR
    geometric = 1.0 - ECLIPSE_UMBRA_HOURS_PER_YEAR / _HOURS_PER_YEAR
    shortfall = ECLIPSE_UMBRA_HOURS_PER_YEAR - outage

    return (
        AvailabilityReading(
            key="A1_whole_year_no_storage",
            denominator="all 8,760 hours",
            interpretation="99.7 per cent of the whole year, with no energy storage",
            implied_outage_hours_per_year=outage,
            requires_storage=False,
            storage_delivery_hours=None,
            is_achievable_without_storage=False,
            note=(
                f"NOT ACHIEVABLE. Full umbra alone is {ECLIPSE_UMBRA_HOURS_PER_YEAR:.0f} h/yr, "
                f"so the geometric ceiling is {geometric:.5f}, below the claimed "
                f"{claimed_availability:.3f}. The reading is arithmetically excluded."
            ),
        ),
        AvailabilityReading(
            key="A2_whole_year_storage_covers_shortfall",
            denominator="all 8,760 hours",
            interpretation="99.7 per cent of the whole year, storage covering the shortfall",
            implied_outage_hours_per_year=outage,
            requires_storage=True,
            storage_delivery_hours=shortfall,
            is_achievable_without_storage=False,
            note=(
                f"Requires delivery from storage for {shortfall:.2f} h/yr, the difference "
                f"between {ECLIPSE_UMBRA_HOURS_PER_YEAR:.0f} h of umbra and the "
                f"{outage:.2f} h the claim allows. Storage location and mass are UNRESOLVED."
            ),
        ),
        AvailabilityReading(
            key="A3_whole_year_storage_covers_all_eclipse",
            denominator="all 8,760 hours",
            interpretation=(
                "storage covers every eclipse; 99.7 per cent then describes other outages"
            ),
            implied_outage_hours_per_year=outage,
            requires_storage=True,
            storage_delivery_hours=ECLIPSE_UMBRA_HOURS_PER_YEAR,
            is_achievable_without_storage=False,
            note=(
                f"Requires delivery from storage for the full {ECLIPSE_UMBRA_HOURS_PER_YEAR:.0f} "
                f"h/yr of umbra, after which the residual {outage:.2f} h/yr is maintenance and "
                f"forced outage. Storage location and mass are UNRESOLVED."
            ),
        ),
        AvailabilityReading(
            key="A4_denominator_excludes_eclipse",
            denominator=f"{_HOURS_PER_YEAR - ECLIPSE_UMBRA_HOURS_PER_YEAR:.0f} non-eclipse hours",
            interpretation="99.7 per cent of non-eclipse time; eclipse is outside the metric",
            implied_outage_hours_per_year=(1.0 - claimed_availability)
            * (_HOURS_PER_YEAR - ECLIPSE_UMBRA_HOURS_PER_YEAR),
            requires_storage=False,
            storage_delivery_hours=None,
            is_achievable_without_storage=True,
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


def storage_scenarios(delivered_power_w: float) -> tuple[StorageScenario, ...]:
    """Energy requirements for each reading that needs storage.

    Args:
        delivered_power_w: Power the system must keep delivering.

    Returns:
        One scenario per storage-requiring reading.
    """
    if delivered_power_w <= 0.0:
        raise ValueError("delivered power must be positive")
    single_j = delivered_power_w * ECLIPSE_MAX_UMBRA_MINUTES * 60.0
    out: list[StorageScenario] = []
    for reading in availability_readings():
        if not reading.requires_storage or reading.storage_delivery_hours is None:
            continue
        annual_j = delivered_power_w * reading.storage_delivery_hours * 3600.0
        out.append(
            StorageScenario(
                reading_key=reading.key,
                delivered_power_w=delivered_power_w,
                single_eclipse_energy_j=single_j,
                single_eclipse_energy_gwh=single_j / 3.6e12,
                annual_energy_j=annual_j,
                annual_energy_gwh=annual_j / 3.6e12,
                note=(
                    "Energy only. Storage mass and location are UNRESOLVED and are not "
                    "estimated here."
                ),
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
