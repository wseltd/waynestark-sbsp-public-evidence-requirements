"""Closure requirements maps: what the public claims would demand of hardware.

What this replaces, and why the replacement is weaker on purpose
------------------------------------------------------------------
The withdrawn evaluation produced a single number -- a minimum platform mass --
by supplying, from its own assumptions, every subsystem the public record omits.
That number described a flat unconcentrated architecture nobody proposed.

This module refuses to produce that object.  Instead it inverts the question:
*given the published claim, what would each subsystem have to achieve for the
claim to close?*  That is answerable from public data alone, because it needs
only the claim, the geometry the claim implies, and conservation.

The output is therefore a **requirements surface**, not a design.  It says what
hardware would have to do, and never asserts that any hardware does it.

The inequality
---------------
    M_total = M_fixed
            + sigma_reflector * A_capture
            + sigma_HCPV     * A_panel
            + sigma_RF       * A_RF
            + M_unresolved
            <= M_boundary

``M_fixed`` is unpopulated (evaluated at zero as an optimistic limiting
assumption) for both targets and is kept in the equation rather than dropped,
because the examined public architecture records do not establish a matched
fixed-subsystem mass ledger for either large-scale revision.

``M_unresolved`` is an explicit interval covering structure, connections,
metrology, attitude control, station-keeping, propellant, radiation protection,
micrometeoroid protection, assembly hardware, redundancy, margin and retained
servicing hardware.  Setting it to zero produces an optimistic algebraic ceiling
(:attr:`ClosureCase.is_zero_unresolved_algebraic_ceiling`; legacy alias
:attr:`ClosureCase.is_pure_law_derived_lower_bound`), never an engineering
allowance; physical unattainability requires independently established positive
additional disjoint uncharged mass.

Why the active-cell area never appears in a mass term
-------------------------------------------------------
At 500x total concentration the cells occupy 16,557 m^2, 0.2 per cent of the
capture area.  Costing that area and calling it the photovoltaic mass would be
an optimistic category error exactly mirroring the pessimistic one that was
withdrawn.  The cell area is computed, reported and **never multiplied by an
areal mass**; the HCPV term is charged over the panel area at capture/4.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from .provenance import UnresolvedValueError
from .targets import (
    ArchitectureTarget,
    capture_derived_areas,
    rf_aperture_area_m2,
)

__all__ = [
    "UNRESOLVED_TERMS",
    "ClosureCase",
    "LegacyClosureMap",
    "SpaceSolar2026Map",
    "legacy_closure_map",
    "space_solar_2026_map",
]

#: Everything ``M_unresolved`` must cover.  Enumerated so that a reader can see
#: what a given allowance is being asked to buy, and so that no term can be
#: quietly dropped by being forgotten rather than by being priced.
UNRESOLVED_TERMS: tuple[str, ...] = (
    "primary and secondary structure",
    "connections and joints",
    "metrology",
    "attitude control",
    "station keeping",
    "propellant",
    "radiation protection",
    "micrometeoroid and orbital debris protection",
    "assembly hardware",
    "redundancy",
    "design margin",
    "retained servicing hardware",
)

#: Non-panel allowances swept, as a fraction of the mass boundary.  Zero yields
#: the optimistic algebraic ceiling (not an engineering allowance).
_UNRESOLVED_FRACTIONS: tuple[float, ...] = (0.0, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60)

#: Complete effective projected-aperture-normalised RF subsystem masses swept,
#: kg/m^2 of projected circular aperture A_RF = pi * (D_RF / 2)^2 (NOT intrinsic
#: surface areal density of manufactured 3D helical layers; see Cash 2019 Sec. 3.1).
_RF_AREAL_MASSES: tuple[float, ...] = (0.05, 0.10, 0.20, 0.30, 0.50, 1.00, 2.00)

#: Effective projected-capture-area-normalised reflector subsystem masses swept,
#: kg/m^2 of projected solar capture area A_capture (physical conical flat-film
#: reflector area exceeds A_capture by a geometry factor > 1; see Cash 2019 Sec. 3.3).
_REFLECTOR_AREAL_MASSES: tuple[float, ...] = (0.005, 0.010, 0.020, 0.050)

#: Heuristic sanity floor for a supplied HCPV assembly areal mass, kg/m^2. Not a
#: physical limit and not an exhaustive detector of area-basis errors (e.g.,
#: 2 kg/m^2 mischarged over 125x cell area becomes 0.016 kg/m^2 and clears it).
_MINIMUM_CREDIBLE_ASSEMBLY_AREAL_MASS_KG_PER_M2: float = 0.01


@dataclass(frozen=True, slots=True)
class ClosureCase:
    """One point of the requirements surface.

    Carries the *allowance* left for the HCPV assembly after every other term is
    paid.  A negative allowance is not an error and is not clipped: it says the
    other terms alone exceed the boundary, which is a result.
    """

    label: str
    reflector_areal_mass_kg_per_m2: float
    rf_areal_mass_kg_per_m2: float
    unresolved_fraction: float
    unresolved_mass_kg: float
    reflector_mass_kg: float
    rf_mass_kg: float
    hcpv_allowance_kg: float
    hcpv_allowance_areal_kg_per_m2: float
    required_hcpv_specific_power_w_per_kg: float | None

    @property
    def is_zero_unresolved_algebraic_ceiling(self) -> bool:
        """Whether this case sets ``M_unresolved`` to zero (optimistic algebraic ceiling).

        Setting ``M_unresolved`` to zero produces an optimistic algebraic ceiling
        conditional on the assumed areal masses, geometry, and disjoint accounting
        partition. It is not an engineering allowance and not a law-derived proof
        of physical unattainability; strict tightening requires independently
        established positive additional disjoint uncharged mass.
        """
        return self.unresolved_fraction == 0.0

    @property
    def is_pure_law_derived_lower_bound(self) -> bool:
        """Legacy compatibility alias for :attr:`is_zero_unresolved_algebraic_ceiling`.

        Retained for backwards API compatibility only; the quantity is an
        optimistic algebraic ceiling at ``M_unresolved = 0``, not a physical
        law-derived bound.
        """
        return self.is_zero_unresolved_algebraic_ceiling

    @property
    def is_feasible_at_all(self) -> bool:
        """Whether any positive HCPV areal mass fits after the other terms."""
        return self.hcpv_allowance_kg > 0.0


@dataclass(frozen=True, slots=True)
class LegacyClosureMap:
    """The legacy requirements surface, and the quantities that set it."""

    revision_id: str
    mass_boundary_kg: float
    capture_area_m2: float
    panel_area_m2: float
    active_cell_area_m2: float
    transmitter_diameter_m: float
    rf_aperture_area_m2: float
    frequency_hz: float
    solar_intercepted_w: float
    optical_output_w: float
    photovoltaic_dc_w: float
    rf_radiated_w: float
    rectenna_dc_w: float
    grid_delivered_w: float
    panel_waste_heat_w_per_m2: float
    rf_areal_power_w_per_m2: float
    rf_waste_heat_w_per_m2: float
    budget_areal_mass_kg_per_m2: float
    published_areal_mass_kg_per_m2: float
    cases: tuple[ClosureCase, ...]
    unresolved_keys: tuple[str, ...] = field(default_factory=tuple)

    @property
    def m_fixed_kg(self) -> float:
        """Unpopulated (evaluated at zero as an optimistic limiting assumption).

        The examined public architecture records do not establish a matched fixed
        subsystem mass ledger for this large-scale revision. The term is retained
        in the inequality so that the empty assignment remains explicit.
        """
        return 0.0

    def best_case(self) -> ClosureCase:
        """The most permissive case: the largest HCPV allowance anywhere on the surface."""
        return max(self.cases, key=lambda c: c.hcpv_allowance_kg)

    def cases_requiring_below(self, specific_power_w_per_kg: float) -> tuple[ClosureCase, ...]:
        """Cases whose required HCPV specific power is at or below a stated figure."""
        return tuple(
            c
            for c in self.cases
            if c.required_hcpv_specific_power_w_per_kg is not None
            and c.required_hcpv_specific_power_w_per_kg <= specific_power_w_per_kg
        )


def legacy_closure_map(
    target: ArchitectureTarget, *, transmitter_diameter_m: float
) -> LegacyClosureMap:
    """Build the legacy requirements surface for one transmitter diameter.

    Args:
        target: The frozen legacy target.
        transmitter_diameter_m: Which of the two conflicting published diameters
            to evaluate.  Both must be run; neither may be selected.

    Returns:
        The surface, with every case carrying the allowance it leaves for the
        complete HCPV assembly.

    Raises:
        UnresolvedValueError: If a required published value is absent.
    """
    areas = capture_derived_areas(target)
    capture = areas["capture_area_m2"]
    panel = areas["panel_area_m2"]
    cell = areas["active_cell_area_m2"]
    a_rf = rf_aperture_area_m2(transmitter_diameter_m)

    optical = target.require("optical_efficiency", "the legacy power chain")
    pv = target.require("photovoltaic_efficiency", "the legacy power chain")
    dcrf = target.require("dc_to_rf_efficiency", "the legacy power chain")
    beam = target.require("beam_capture_efficiency", "the legacy power chain")
    rfdc = target.require("rf_to_dc_efficiency", "the legacy power chain")
    final = target.require("final_dc_to_grid_efficiency", "the legacy power chain")
    boundary = target.require("platform_mass_boundary_kg", "the closure inequality")

    from .targets import AM0_W_PER_M2

    solar = capture * AM0_W_PER_M2
    optical_w = solar * optical
    pv_dc = optical_w * pv
    rf_w = pv_dc * dcrf
    captured = rf_w * beam
    rect_dc = captured * rfdc
    grid = rect_dc * final

    cases: list[ClosureCase] = []
    for reflector_sigma in _REFLECTOR_AREAL_MASSES:
        for rf_sigma in _RF_AREAL_MASSES:
            for fraction in _UNRESOLVED_FRACTIONS:
                unresolved = fraction * boundary
                reflector_mass = reflector_sigma * capture
                rf_mass = rf_sigma * a_rf
                allowance = boundary - reflector_mass - rf_mass - unresolved
                areal = allowance / panel
                required = pv_dc / allowance if allowance > 0.0 else None
                cases.append(
                    ClosureCase(
                        label=(f"refl{reflector_sigma:g}/rf{rf_sigma:g}/unres{fraction:.0%}"),
                        reflector_areal_mass_kg_per_m2=reflector_sigma,
                        rf_areal_mass_kg_per_m2=rf_sigma,
                        unresolved_fraction=fraction,
                        unresolved_mass_kg=unresolved,
                        reflector_mass_kg=reflector_mass,
                        rf_mass_kg=rf_mass,
                        hcpv_allowance_kg=allowance,
                        hcpv_allowance_areal_kg_per_m2=areal,
                        required_hcpv_specific_power_w_per_kg=required,
                    )
                )

    return LegacyClosureMap(
        revision_id=target.revision_id,
        mass_boundary_kg=boundary,
        capture_area_m2=capture,
        panel_area_m2=panel,
        active_cell_area_m2=cell,
        transmitter_diameter_m=transmitter_diameter_m,
        rf_aperture_area_m2=a_rf,
        frequency_hz=target.require("frequency_hz", "the RF lineage"),
        solar_intercepted_w=solar,
        optical_output_w=optical_w,
        photovoltaic_dc_w=pv_dc,
        rf_radiated_w=rf_w,
        rectenna_dc_w=rect_dc,
        grid_delivered_w=grid,
        panel_waste_heat_w_per_m2=(optical_w - pv_dc) / panel,
        rf_areal_power_w_per_m2=rf_w / a_rf,
        rf_waste_heat_w_per_m2=(pv_dc - rf_w) / a_rf,
        budget_areal_mass_kg_per_m2=boundary / capture,
        published_areal_mass_kg_per_m2=target.require(
            "whole_satellite_areal_mass_kg_per_m2", "the budget comparison"
        ),
        cases=tuple(cases),
        unresolved_keys=target.unresolved_keys(),
    )


@dataclass(frozen=True, slots=True)
class SpaceSolar2026Map:
    """The 2026 conditional surface.

    Conditional because the transmitter diameter and the concentration
    architecture are both absent from the public record.  Every row therefore
    names the diameter it assumed, and no row may be quoted without it.
    """

    revision_id: str
    mass_target_kg: float
    mass_target_label: str
    capture_area_m2: float
    frequency_hz: float
    incident_solar_w: float
    photovoltaic_dc_w: float
    rf_emitted_w: float
    delivered_w: float
    rectenna_diameter_m: float
    rectenna_area_m2: float
    diameters_m: tuple[float, ...]
    rows: tuple[dict[str, float], ...]
    unresolved_keys: tuple[str, ...] = field(default_factory=tuple)

    @property
    def panel_area_is_public(self) -> bool:
        """Always ``False``: no concentration architecture is stated for 2026."""
        return False


def space_solar_2026_map(
    target: ArchitectureTarget,
    *,
    diameters_m: tuple[float, ...] = (500.0, 750.0, 1000.0, 1250.0, 1500.0, 1700.0),
) -> SpaceSolar2026Map:
    """Build the 2026 conditional surface over transmitter diameter.

    The diameters are a **declared scan**, not a selection.  The examined public
    architecture records do not establish a transmitter diameter for this system,
    and choosing one would manufacture a precision the record does not support.
    """
    incident = target.require("incident_solar_power_w", "the 2026 power chain")
    pv = target.require("photovoltaic_efficiency", "the 2026 power chain")
    dcrf = target.require("dc_to_rf_and_antenna_efficiency", "the 2026 power chain")
    atm = target.require("atmospheric_transmission", "the 2026 power chain")
    coll = target.require("rectenna_collection_efficiency", "the 2026 power chain")
    conv = target.require("conversion_and_delivery_efficiency", "the 2026 power chain")
    mass = target.require("implied_platform_mass_kg", "the 2026 conditional surface")
    capture = target.require("capture_area_m2", "the 2026 conditional surface")
    rect_d = target.require("rectenna_diameter_m", "the 2026 ground segment")

    pv_dc = incident * pv
    rf_w = pv_dc * dcrf
    delivered = rf_w * atm * coll * conv

    rows: list[dict[str, float]] = []
    for diameter in diameters_m:
        a_rf = rf_aperture_area_m2(diameter)
        for rf_sigma in _RF_AREAL_MASSES:
            for fraction in _UNRESOLVED_FRACTIONS:
                unresolved = fraction * mass
                rf_mass = rf_sigma * a_rf
                allowance = mass - rf_mass - unresolved
                rows.append(
                    {
                        "transmitter_diameter_m": diameter,
                        "rf_aperture_area_m2": a_rf,
                        "rf_areal_mass_kg_per_m2": rf_sigma,
                        "rf_mass_kg": rf_mass,
                        "unresolved_fraction": fraction,
                        "unresolved_mass_kg": unresolved,
                        "hcpv_and_remainder_allowance_kg": allowance,
                        "required_hcpv_specific_power_w_per_kg": (
                            pv_dc / allowance if allowance > 0.0 else float("nan")
                        ),
                        "rf_areal_power_w_per_m2": rf_w / a_rf,
                        "rf_waste_heat_w_per_m2": (pv_dc - rf_w) / a_rf,
                    }
                )

    return SpaceSolar2026Map(
        revision_id=target.revision_id,
        mass_target_kg=mass,
        mass_target_label="MANUFACTURER_CLAIM_DERIVED_MASS_TARGET",
        capture_area_m2=capture,
        frequency_hz=target.require("frequency_hz", "the 2026 RF lineage"),
        incident_solar_w=incident,
        photovoltaic_dc_w=pv_dc,
        rf_emitted_w=rf_w,
        delivered_w=delivered,
        rectenna_diameter_m=rect_d,
        rectenna_area_m2=math.pi / 4.0 * rect_d**2,
        diameters_m=diameters_m,
        rows=tuple(rows),
        unresolved_keys=target.unresolved_keys(),
    )


def assert_no_cell_area_mass_term(map_: LegacyClosureMap, hcpv_mass_kg: float) -> None:
    """Refuse an HCPV mass that was evidently charged over the cell area.

    A guard against the optimistic mirror of the withdrawn error.  If a claimed
    HCPV mass divided by the *cell* area gives a plausible areal mass while the
    same mass over the *panel* area gives an implausibly small one, the mass was
    charged over the wrong area by a factor of 125.
    """
    if hcpv_mass_kg <= 0.0:
        raise ValueError("an HCPV assembly mass must be positive")
    over_panel = hcpv_mass_kg / map_.panel_area_m2
    # 10 g/m^2 is the floor below which no COMPLETE assembly is credible: the
    # thinnest bare blanket anywhere in this project is 0.1501 kg/m^2, and a
    # concentrating assembly carries optics and structure besides. A mass
    # charged over the cell area instead of the panel area is 125x too small,
    # so it lands far below this floor and is caught.
    if over_panel < _MINIMUM_CREDIBLE_ASSEMBLY_AREAL_MASS_KG_PER_M2:
        raise UnresolvedValueError(
            f"an HCPV assembly mass of {hcpv_mass_kg:,.0f} kg is {over_panel:.2e} kg/m^2 over "
            f"the {map_.panel_area_m2:,.0f} m^2 panel area, which no assembly achieves. It was "
            f"probably charged over the {map_.active_cell_area_m2:,.0f} m^2 CELL area instead, "
            f"a factor of {map_.panel_area_m2 / map_.active_cell_area_m2:.0f}. The cell area is "
            f"never a mass basis."
        )
