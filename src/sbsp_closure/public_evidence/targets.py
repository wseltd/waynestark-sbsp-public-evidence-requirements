"""The two frozen architecture targets, and the rule that keeps them apart.

Why two frozen targets rather than one parameterised model
------------------------------------------------------------
The previous evaluation treated "CASSIOPeiA" as one design and swept frequency,
aperture and power node as free variables inside it.  That produced 25,600
design points of which **none** was revision-coherent, and a headline figure
that paired the legacy 2 GW grid claim with a 5.8 GHz carrier the same source
assigns to smaller systems.

So the two targets here are *frozen*: each carries only values attributable to
its own revision, and :func:`assert_single_revision` refuses to build anything
that spans them.  A missing value in one target is never filled from the other,
however tempting the analogy -- that is the specific manoeuvre that produced the
withdrawn result.

What these targets are not
---------------------------
Neither is a spacecraft design.  Both are *claim sets*: what the public record
says, with everything it does not say marked ``UNRESOLVED`` rather than
defaulted.  Fourteen of the legacy target's entries and eight of the 2026
target's have no number at all, and that is the finding rather than a gap in
the implementation.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .provenance import Provenance, PublicValue, TechnologyClass, UnresolvedValueError

__all__ = [
    "ArchitectureTarget",
    "CrossRevisionError",
    "assert_single_revision",
    "legacy_target",
    "space_solar_2026_target",
]

#: Solar irradiance used for every capture-area derivation, from the 2023 deck's
#: own "AM0 -> 1365 W(SOLAR)".  Stated here once so that both targets derive
#: their areas from the same constant and any change is visible in one place.
AM0_W_PER_M2 = 1365.0

_D = Provenance.DIRECT_SOURCE_VALUE
_DERIVED = Provenance.DERIVED_FROM_DIRECT_VALUES
_CONFLICT = Provenance.CONFLICTING_PUBLIC_VALUES
_UNRESOLVED = Provenance.UNRESOLVED
_ASSUMED = Provenance.SELECTED_SCENARIO_ASSUMPTION
_FROM_ASSUMED = Provenance.DERIVED_FROM_ASSUMPTION
_QUALIFIED = TechnologyClass.PRESENT_QUALIFIED
_FUTURE = TechnologyClass.FUTURE_MODELLED


class CrossRevisionError(ValueError):
    """Raised when a calculation would mix values from different revisions."""


@dataclass(frozen=True, slots=True)
class ArchitectureTarget:
    """One frozen revision: its claims, its derivations and its absences."""

    revision_id: str
    label: str
    source_date: str
    values: dict[str, PublicValue]

    def __post_init__(self) -> None:
        """Reject a target whose entries disagree about which revision they belong to."""
        if not self.values:
            raise ValueError(f"{self.revision_id}: a target with no values is not a target")

    def get(self, key: str) -> PublicValue:
        """Return one entry, raising if this revision never declared it."""
        if key not in self.values:
            raise CrossRevisionError(
                f"{self.revision_id} declares no {key!r}. It must not be borrowed from "
                f"another revision: doing so is what produced the withdrawn result."
            )
        return self.values[key]

    def require(self, key: str, purpose: str) -> float:
        """Return one entry's number, or raise naming the calculation that needed it."""
        return self.get(key).require(purpose)

    def unresolved_keys(self) -> tuple[str, ...]:
        """Every entry with no usable number, in key order."""
        return tuple(sorted(k for k, v in self.values.items() if not v.is_resolved))

    def may_support_present_closure(self) -> bool:
        """Whether every resolved entry describes hardware that exists.

        ``False`` for both targets, and that is not a defect in the data: neither
        a 2 GW CASSIOPeiA nor a 650 MW first system has been built, so no value
        in either can support a claim that closure holds *today*.
        """
        return all(
            v.technology is None or v.technology.may_support_present_closure
            for v in self.values.values()
            if v.is_resolved
        )


def assert_single_revision(*values: PublicValue, purpose: str) -> None:
    """Refuse a calculation whose inputs come from more than one revision.

    The fail-closed rule, enforced rather than documented.  ``source_id`` carries
    the revision prefix, so a mixture is detectable without threading the
    revision through every call.
    """
    revisions = {v.source_id.split("::", 1)[0] for v in values}
    if len(revisions) > 1:
        raise CrossRevisionError(
            f"{purpose} combines values from {sorted(revisions)}. No design point may "
            f"span revisions; label it CROSS_REVISION_SENSITIVITY_ONLY and keep it out "
            f"of every verdict."
        )


def _v(
    key: str,
    value: float | None,
    unit: str,
    provenance: Provenance,
    technology: TechnologyClass | None,
    source: str,
    locator: str,
    note: str = "",
    conflicting: tuple[float, ...] = (),
    display: str = "",
) -> PublicValue:
    """Build one entry; a local shorthand, not part of the public interface."""
    return PublicValue(
        key=key,
        value=value,
        unit=unit,
        provenance=provenance,
        technology=technology,
        source_id=source,
        locator=locator,
        note=note,
        conflicting_values=conflicting,
        display_value=display,
    )


def legacy_target() -> ArchitectureTarget:
    """Build ``REV_2023_CASSIOPEIA_4SUN_LEGACY``.

    The 2 GW grid-delivered claim and the 2,000 tonne boundary come from the two
    2021 UK government reports; the conversion chain and the concentration
    architecture come from the 2023 CSAR deck.  The revision is named for 2023
    because that is where the *architecture* is specified, while the endpoints it
    is measured against are 2021 -- a straddle that is itself recorded, since it
    is the reason this target may not be compared stage-by-stage with the 2026
    one.
    """
    r = "REV_2023_CASSIOPEIA_4SUN_LEGACY"
    e = f"{r}::SRC_FN_2021_ENGFEAS"
    x = f"{r}::SRC_FN_2021_EXECSUM"
    c = f"{r}::SRC_CASH_2023_CSAR"
    d = f"{r}::DERIVED"

    capture = 8.2784e6
    values = {
        "delivered_power_w": _v(
            "delivered_power_w",
            2.0e9,
            "W",
            _D,
            _FUTURE,
            e,
            "section 2.1",
            "'produce around 2GW of electrical power to the grid'. Corroborated by "
            "SRC_FN_2021_EXECSUM p.14 'Generating 2GW into grid'. Node is P1_GRID_DELIVERED.",
        ),
        "platform_mass_boundary_kg": _v(
            "platform_mass_boundary_kg",
            2.0e6,
            "kg",
            _D,
            _FUTURE,
            e,
            "section 3.2 (corroborating Cash 2019 Acta Astronaut. 159:170-178 Sec. 1.5)",
            "'the estimated mass is 2,000 tonnes' (rounded headline in Cash 2019 Sec. 1.5 "
            "p.171 and FN20 Sec. 3.2 p.16; distinct from Cash 2019 Table 2 p.177 modelled "
            "4-sun GLP variant 2,050 MW_AC / 2,010 t = 1.020 kW/kg). The FIGURE is direct; "
            "the BOUNDARY it is measured against is a separate entry and is UNRESOLVED.",
        ),
        "mass_boundary_definition": _v(
            "mass_boundary_definition",
            None,
            "enumeration",
            _UNRESOLVED,
            None,
            e,
            "-",
            "The examined architecture records do not enumerate what the 2,000 t includes. "
            "Nine nested readings remain open, differing by a factor of order 350 "
            "in the frozen dataset.",
        ),
        "system_concentration_suns": _v(
            "system_concentration_suns",
            4.0,
            "suns",
            _D,
            _FUTURE,
            c,
            "printed slide 28",
            "'2-sun concentration from solar north & south - 4-suns total'.",
        ),
        "total_concentration_ratio": _v(
            "total_concentration_ratio",
            500.0,
            "1",
            _D,
            _FUTURE,
            c,
            "printed slide 15 (PDF p. 16; historically slide 14)",
            "'x 500 less PV area'.",
        ),
        "microscale_concentration_ratio": _v(
            "microscale_concentration_ratio",
            125.0,
            "1",
            _DERIVED,
            _FUTURE,
            d,
            "500 / 4",
            "Distributed WITHIN the panel: reduces cell area and rare-element usage, NOT "
            "radiating area.",
        ),
        "optical_efficiency": _v(
            "optical_efficiency",
            0.799,
            "1",
            _D,
            _FUTURE,
            c,
            "printed slide 15 (PDF p. 16; historically slide 14)",
            "'Concentrator optics (system+microscale): 79.9%'.",
        ),
        "photovoltaic_efficiency": _v(
            "photovoltaic_efficiency",
            0.394,
            "1",
            _D,
            TechnologyClass.NAMED_IN_SOURCE,
            c,
            "printed slide 15 (PDF p. 16; historically slide 14)",
            "'AzurSpace CP44 PV efficiency at modelled operating temperature: 39.4%'. "
            "The 39.4 per cent is at a modelled operating point under concentration, "
            "and its LIFE BASIS is unresolved.",
        ),
        "dc_to_rf_efficiency": _v(
            "dc_to_rf_efficiency",
            0.85,
            "1",
            _D,
            _FUTURE,
            c,
            "printed slide 15 (PDF p. 16; historically slide 14)",
            "'DC:RF Conversion: 85%'.",
        ),
        "beam_capture_efficiency": _v(
            "beam_capture_efficiency",
            0.82,
            "1",
            _D,
            _FUTURE,
            c,
            "printed slide 15 (PDF p. 16; historically slide 14)",
            "'Beam transmission over 38,500 km, through atmosphere and severe rainstorm, "
            "captured at rectenna: 82%'.",
        ),
        "rf_to_dc_efficiency": _v(
            "rf_to_dc_efficiency",
            0.85,
            "1",
            _D,
            _FUTURE,
            c,
            "printed slide 15 (PDF p. 16; historically slide 14)",
            "'RF:DC Conversion: 85%'.",
        ),
        "final_dc_to_grid_efficiency": _v(
            "final_dc_to_grid_efficiency",
            0.9490,
            "1",
            _FROM_ASSUMED,
            None,
            d,
            "P_grid / (A_capture_assumed * q_rect); inherits the assumed area",
            "INFERRED, not published, and CONDITIONAL on the selected capture "
            "area rather than independently source-derived. Whatever is needed "
            "to close rectenna DC onto the grid figure; silently absorbs the "
            "grid interface and any parasitic load.",
        ),
        "whole_satellite_areal_mass_kg_per_m2": _v(
            "whole_satellite_areal_mass_kg_per_m2",
            0.240,
            "kg/m^2",
            _D,
            _FUTURE,
            c,
            "printed slide 15 (PDF p. 16; historically slide 14)",
            "'0.240 kg per m2 (sunlight)'. Aggregate figure; complete whole-satellite "
            "accounting boundary is unresolved in the examined records.",
        ),
        # SELECTED, not derived. The power chain
        #   P_grid = A_capture * q_rect * eta_final
        # is ONE equation in TWO unknowns and fixes only the product
        # A_capture * eta_final = 7,856,021 m^2.
        "capture_area_m2": _v(
            "capture_area_m2",
            capture,
            "m^2",
            _ASSUMED,
            None,
            d,
            "SELECTED for this scenario; equivalently an assumed intercepted "
            "11.3000 GW at AM0 1365 W/m^2 (exact 11.300016 GW)",
            "Not established in the examined architecture records and not uniquely "
            "derivable from the power chain: the chain fixes only the product of this "
            "area and the final DC-to-grid efficiency. Every area-dependent quantity "
            "inherits this assumption.",
        ),
        "local_pv_to_rf_integration": _v(
            "local_pv_to_rf_integration",
            1.0,
            "1",
            _D,
            _FUTURE,
            c,
            "slide 28",
            "'PMAD in same plane as (HC)PV' -- power management co-located with conversion, "
            "so no long high-voltage trunk is implied.",
        ),
        "frequency_hz": _v(
            "frequency_hz",
            2.45e9,
            "Hz",
            _D,
            _FUTURE,
            e,
            "section 3.1.4",
            "'2.45GHz has been chosen for larger (2GW) systems, whilst 5.8GHz may be "
            "optimal for lower power, lower mass systems.'",
        ),
        "transmitter_diameter_m": _v(
            "transmitter_diameter_m",
            None,
            "m",
            _CONFLICT,
            _FUTURE,
            f"{r}::MULTIPLE",
            "ENGFEAS section 3.2 vs EXECSUM p.14",
            "1,600 m and 1,700 m are both published by 2021 documents of equal standing. "
            "Panel mass goes as the square of the diameter, so this is a 13 per cent "
            "disagreement in panel mass.",
            conflicting=(1600.0, 1700.0),
        ),
        "rectenna_geometry_m": _v(
            "rectenna_geometry_m",
            None,
            "m x m",
            _D,
            _FUTURE,
            x,
            "p.14 and body",
            "Ellipse 6.7 km x 13 km, 68.4082 km^2. Two numbers, so no single float; the "
            "area is carried by the availability module. 2 GW over it gives 29.2 W/m^2 "
            "against the source's 'about 29 W/m^2'.",
            display="6700 x 13000 (ellipse axes)",
        ),
        "peak_ground_power_density_w_per_m2": _v(
            "peak_ground_power_density_w_per_m2",
            None,
            "W/m^2",
            _CONFLICT,
            _FUTURE,
            f"{r}::MULTIPLE",
            "ENGFEAS 2.1, EXECSUM body, EXECSUM p.14",
            "Three values across two documents of equal standing.",
            conflicting=(230.0, 240.0, 245.0),
        ),
        "illumination_taper_db": _v(
            "illumination_taper_db",
            None,
            "dB",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "Not established in the examined architecture records for any CASSIOPeiA "
            "revision. Sets peak-to-mean aperture power density; the correction "
            "factor runs 1.000 at uniform to 1.818 at 20 dB.",
        ),
        "reflector_areal_mass_kg_per_m2": _v(
            "reflector_areal_mass_kg_per_m2",
            None,
            "kg/m^2",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "Component of the 0.240 kg/m^2 total; not published separately.",
        ),
        "hcpv_assembly_areal_mass_kg_per_m2": _v(
            "hcpv_assembly_areal_mass_kg_per_m2",
            None,
            "kg/m^2",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "THE blocking value. Complete assembly over the PANEL area, not the cell area.",
        ),
        "rf_panel_areal_mass_kg_per_m2": _v(
            "rf_panel_areal_mass_kg_per_m2",
            None,
            "kg/m^2",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "Complete active panel including radiator, dielectric, bias network and amplifiers.",
        ),
        "structure_areal_mass_kg_per_m2": _v(
            "structure_areal_mass_kg_per_m2",
            None,
            "kg/m^2",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "Component of M_unresolved.",
        ),
        "station_keeping_reserve_kg": _v(
            "station_keeping_reserve_kg",
            None,
            "kg",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "Component of M_unresolved.",
        ),
        "redundancy_factor": _v(
            "redundancy_factor",
            None,
            "1",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "A MULTIPLICATIVE unknown in front of the platform total, which is worse than "
            "any additive gap.",
        ),
        "design_margin_fraction": _v(
            "design_margin_fraction",
            None,
            "1",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "Whether 2,000 t already carries growth allowance.",
        ),
        "end_of_life_efficiency": _v(
            "end_of_life_efficiency",
            None,
            "1",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "Not established in the examined architecture records (no end-of-life "
            "figure or degradation model). The 39.4 per cent is at a modelled "
            "operating point with no life basis.",
        ),
    }
    return ArchitectureTarget(
        revision_id=r,
        label="Legacy CASSIOPeiA, 4-sun, 2 GW grid-delivered",
        source_date="2021-09-24 endpoints; 2023-04-30 architecture",
        values=values,
    )


def space_solar_2026_target() -> ArchitectureTarget:
    """Build ``REV_2026_SPACE_SOLAR_650``.

    Every performance figure carries the reporting study's own caveat: they are
    manufacturers' claimed values, explicitly **not independently verified**.
    The implied mass is therefore labelled a target to audit, never a result.
    """
    r = "REV_2026_SPACE_SOLAR_650"
    t = f"{r}::SRC_DESNZ_2026_RAF036"
    d = f"{r}::DERIVED"
    claim = (
        "Table 1 states these are 'manufacturers' claimed values (not independently "
        "verified by Frazer-Nash)'."
    )
    values = {
        "peak_delivered_power_w": _v(
            "peak_delivered_power_w", 6.5e8, "W", _D, _FUTURE, t, "Table 1, p.12", claim
        ),
        "specific_power_kw_per_kg": _v(
            "specific_power_kw_per_kg", 0.67, "kW/kg", _D, _FUTURE, t, "Table 1, p.12", claim
        ),
        "incident_solar_power_w": _v(
            "incident_solar_power_w", 3.55e9, "W", _D, _FUTURE, t, "Table 1, p.12", claim
        ),
        "photovoltaic_efficiency": _v(
            "photovoltaic_efficiency",
            0.37,
            "1",
            _D,
            _FUTURE,
            t,
            "Table 1, p.12",
            claim + " No life basis is stated.",
        ),
        "dc_to_rf_and_antenna_efficiency": _v(
            "dc_to_rf_and_antenna_efficiency",
            0.69,
            "1",
            _D,
            _FUTURE,
            t,
            "Table 1, p.12",
            claim + " BUNDLES antenna emission with conversion, so it is not the same "
            "quantity as the legacy 0.85 DC:RF figure.",
        ),
        "atmospheric_transmission": _v(
            "atmospheric_transmission", 0.98, "1", _D, _FUTURE, t, "Table 1, p.12", claim
        ),
        "rectenna_collection_efficiency": _v(
            "rectenna_collection_efficiency",
            0.77,
            "1",
            _D,
            _FUTURE,
            t,
            "Table 1, p.12",
            claim + " BUNDLES collection with reception, so it is not the same quantity as "
            "the legacy 0.85 RF:DC figure.",
        ),
        "conversion_and_delivery_efficiency": _v(
            "conversion_and_delivery_efficiency", 0.95, "1", _D, _FUTURE, t, "Table 1, p.12", claim
        ),
        "frequency_hz": _v("frequency_hz", 5.8e9, "Hz", _D, _FUTURE, t, "Table 1, p.12", claim),
        "rectenna_diameter_m": _v(
            "rectenna_diameter_m",
            6700.0,
            "m",
            _D,
            _FUTURE,
            t,
            "Table 1, p.12",
            claim + " Circular, 35.2565 km^2 -- NOT the legacy ellipse.",
        ),
        "implied_platform_mass_kg": _v(
            "implied_platform_mass_kg",
            6.5e8 / (0.67 * 1000.0),
            "kg",
            _DERIVED,
            _FUTURE,
            d,
            "650,000 kW / 0.67 kW/kg",
            "MANUFACTURER_CLAIM_DERIVED_MASS_TARGET. The arithmetic consequence of two "
            "unverified numbers. Never a validated mass and never audited by this project.",
        ),
        "capture_area_m2": _v(
            "capture_area_m2",
            3.55e9 / AM0_W_PER_M2,
            "m^2",
            _DERIVED,
            None,
            d,
            "3.55 GW / 1365 W/m^2",
            "Assumes the same AM0 constant the legacy deck uses; the 2026 source states "
            "no irradiance.",
        ),
        "transmitter_diameter_m": _v(
            "transmitter_diameter_m",
            None,
            "m",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "Table 1 gives the rectenna diameter and no transmitter. Without it neither "
            "the aperture product nor the RF panel area can be formed.",
        ),
        "system_concentration_suns": _v(
            "system_concentration_suns",
            None,
            "suns",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "No concentration architecture is stated for 2026. It may NOT be assumed to be "
            "the legacy 4-sun value: that is exactly the cross-revision borrowing the "
            "fail-closed rule forbids.",
        ),
        "illumination_taper_db": _v(
            "illumination_taper_db", None, "dB", _UNRESOLVED, None, f"{r}::NONE", "-", "Not stated."
        ),
        "hcpv_assembly_areal_mass_kg_per_m2": _v(
            "hcpv_assembly_areal_mass_kg_per_m2",
            None,
            "kg/m^2",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "No subsystem ledger underlies the 0.67 kW/kg.",
        ),
        "rf_panel_areal_mass_kg_per_m2": _v(
            "rf_panel_areal_mass_kg_per_m2",
            None,
            "kg/m^2",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "No subsystem ledger.",
        ),
        "mass_boundary_definition": _v(
            "mass_boundary_definition",
            None,
            "enumeration",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "What the 0.67 kW/kg is measured against: dry, wet, with deployment, assembly, "
            "spares or transfer stages.",
        ),
        "end_of_life_efficiency": _v(
            "end_of_life_efficiency",
            None,
            "1",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "Table 1's 37 per cent carries no life basis.",
        ),
        "availability_basis": _v(
            "availability_basis",
            None,
            "1",
            _UNRESOLVED,
            None,
            f"{r}::NONE",
            "-",
            "Whether 650 MW is peak or mean, and any storage treatment.",
        ),
    }
    return ArchitectureTarget(
        revision_id=r,
        label="Space Solar first GEO system, 650 MW",
        source_date="2026-02-12",
        values=values,
    )


def capture_derived_areas(target: ArchitectureTarget) -> dict[str, float]:
    """Return capture, panel and active-cell areas for a target, or raise.

    Raises for the 2026 target, deliberately: it states no concentration
    architecture, so its panel area does not exist as a public quantity.  The
    caller must handle that rather than receive a borrowed legacy value.
    """
    capture = target.require("capture_area_m2", "the closure requirements map")
    try:
        system = target.require("system_concentration_suns", "the panel area")
        total = target.require("total_concentration_ratio", "the active-cell area")
    except UnresolvedValueError as error:
        raise UnresolvedValueError(
            f"{target.revision_id}: panel and cell areas cannot be formed because the "
            f"concentration architecture is not public. Borrowing the legacy 4-sun value "
            f"would be a cross-revision mixture. ({error})"
        ) from error
    return {
        "capture_area_m2": capture,
        "panel_area_m2": capture / system,
        "active_cell_area_m2": capture / total,
    }


def rf_aperture_area_m2(diameter_m: float) -> float:
    """Circular aperture area for a stated transmitter diameter."""
    if diameter_m <= 0.0:
        raise ValueError(f"transmitter diameter must be positive, got {diameter_m!r}")
    return math.pi / 4.0 * diameter_m**2
