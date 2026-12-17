"""Tests for the public-evidence closure requirements maps.

Expectations are hand-derived from the published values, never obtained by
running the function and recording what came back.

The tests that matter most are the **refusals**: that a blank cannot become a
zero, that a revision cannot be crossed, that a modelled concept cannot support
a present-closure claim, and that the active-cell area cannot become a mass
basis.  Each of those guards a specific way this audit has already gone wrong
once.
"""

from __future__ import annotations

import math
import pathlib
from pathlib import Path

import pytest

from sbsp_closure.public_evidence.availability import (
    ECLIPSE_UMBRA_HOURS_PER_YEAR,
    availability_readings,
    ground_mass_cases,
    legacy_rectenna_area_m2,
    space_solar_2026_rectenna_area_m2,
    storage_scenarios,
)
from sbsp_closure.public_evidence.closure_map import (
    assert_no_cell_area_mass_term,
    legacy_closure_map,
    space_solar_2026_map,
)
from sbsp_closure.public_evidence.provenance import (
    Provenance,
    PublicValue,
    TechnologyClass,
    UnresolvedValueError,
)
from sbsp_closure.public_evidence.svg import Figure
from sbsp_closure.public_evidence.targets import (
    CrossRevisionError,
    assert_single_revision,
    capture_derived_areas,
    legacy_target,
    space_solar_2026_target,
)
from sbsp_closure.public_evidence.technology import (
    TECHNOLOGY_REGISTER,
    TechnologyEntry,
    VerificationStatus,
    assert_no_future_modelled_in,
    entries_for,
)


@pytest.fixture(scope="module")
def legacy():
    """The frozen legacy target."""
    return legacy_target()


@pytest.fixture(scope="module")
def modern():
    """The frozen 2026 target."""
    return space_solar_2026_target()


@pytest.fixture(scope="module")
def legacy_map(legacy):
    """Legacy requirements surface at the larger conflicting diameter."""
    return legacy_closure_map(legacy, transmitter_diameter_m=1700.0)


# ---------------------------------------------------------------------------
# a blank is never a zero
# ---------------------------------------------------------------------------


def test_unresolved_value_may_not_carry_a_number():
    """The single most important guard: an absence cannot become a datum."""
    with pytest.raises(UnresolvedValueError, match=r"converts a gap into a datum|has no single"):
        PublicValue(
            key="x",
            value=0.0,
            unit="kg",
            provenance=Provenance.UNRESOLVED,
            technology=None,
            source_id="R::NONE",
            locator="-",
        )


def test_conflicting_provenance_needs_at_least_two_values():
    """A conflict with one value is not a conflict."""
    with pytest.raises(UnresolvedValueError, match="at least two"):
        PublicValue(
            key="x",
            value=None,
            unit="m",
            provenance=Provenance.CONFLICTING_PUBLIC_VALUES,
            technology=None,
            source_id="R::MULTIPLE",
            locator="-",
            conflicting_values=(1.0,),
        )


def test_require_names_the_calculation_that_stopped(legacy):
    """A failure must say which calculation needed the value, not only which key."""
    with pytest.raises(UnresolvedValueError, match="the closure inequality"):
        legacy.require("illumination_taper_db", "the closure inequality")


def test_conflicting_diameter_reports_both_published_values(legacy):
    """The two 2021 diameters are both carried and neither is selected."""
    entry = legacy.get("transmitter_diameter_m")
    assert entry.value is None
    assert entry.conflicting_values == (1600.0, 1700.0)
    with pytest.raises(UnresolvedValueError, match=r"1600\.0, 1700\.0"):
        entry.require("the aperture area")


def test_legacy_has_thirteen_unresolved_entries(legacy):
    """The count is a finding; if it drops, something was filled in without a source."""
    assert len(legacy.unresolved_keys()) == 13
    assert "hcpv_assembly_areal_mass_kg_per_m2" in legacy.unresolved_keys()
    assert "illumination_taper_db" in legacy.unresolved_keys()


def test_2026_has_eight_unresolved_entries(modern):
    """Including the two that block any 2026 mass statement."""
    unresolved = modern.unresolved_keys()
    assert len(unresolved) == 8
    assert "transmitter_diameter_m" in unresolved
    assert "system_concentration_suns" in unresolved


# ---------------------------------------------------------------------------
# no design point spans revisions
# ---------------------------------------------------------------------------


def test_values_from_two_revisions_cannot_be_combined(legacy, modern):
    """The fail-closed rule, enforced rather than documented."""
    with pytest.raises(CrossRevisionError, match="No design point may span revisions"):
        assert_single_revision(
            legacy.get("frequency_hz"),
            modern.get("frequency_hz"),
            purpose="a hybrid frequency study",
        )


def test_values_from_one_revision_are_accepted(legacy):
    """The guard must not fire on coherent input."""
    assert_single_revision(
        legacy.get("frequency_hz"),
        legacy.get("optical_efficiency"),
        purpose="the legacy chain",
    )


def test_borrowing_an_undeclared_key_is_refused(modern):
    """2026 declares no optical efficiency; it may not be taken from the legacy deck."""
    with pytest.raises(CrossRevisionError, match="must not be borrowed"):
        modern.get("optical_efficiency")


def test_2026_panel_area_cannot_be_formed(modern):
    """No concentration architecture is public for 2026, so no panel area exists."""
    with pytest.raises(UnresolvedValueError, match="Borrowing the legacy 4-sun value"):
        capture_derived_areas(modern)


# ---------------------------------------------------------------------------
# geometry, hand-derived
# ---------------------------------------------------------------------------


def test_legacy_areas_are_capture_over_four_and_over_five_hundred(legacy_map):
    """8.2784e6 / 4 = 2.0696e6 and / 500 = 16,556.8, by hand."""
    assert legacy_map.capture_area_m2 == pytest.approx(8.2784e6)
    assert legacy_map.panel_area_m2 == pytest.approx(2.0696e6)
    assert legacy_map.active_cell_area_m2 == pytest.approx(16556.8)
    assert legacy_map.panel_area_m2 / legacy_map.active_cell_area_m2 == pytest.approx(125.0)


def test_rf_aperture_area_is_a_circle(legacy_map):
    """pi/4 x 1700^2 = 2,269,800.7 m^2."""
    assert legacy_map.rf_aperture_area_m2 == pytest.approx(math.pi / 4.0 * 1700.0**2)
    assert legacy_map.rf_aperture_area_m2 == pytest.approx(2.2698e6, rel=1e-4)


# ---------------------------------------------------------------------------
# the legacy chain, hand-derived
# ---------------------------------------------------------------------------


def test_legacy_chain_reproduces_the_published_values(legacy_map):
    """1365 x 0.799 x 0.394 x 0.85 x 0.82 x 0.85 = 254.582 W/m^2 of sunlight."""
    per_m2 = 1365.0 * 0.799 * 0.394 * 0.85 * 0.82 * 0.85
    assert per_m2 == pytest.approx(254.582, rel=1e-5)
    assert legacy_map.rectenna_dc_w == pytest.approx(per_m2 * 8.2784e6)
    assert legacy_map.rectenna_dc_w / 1e9 == pytest.approx(2.1075, rel=1e-4)
    assert legacy_map.grid_delivered_w / 1e9 == pytest.approx(2.0, rel=1e-3)
    assert legacy_map.solar_intercepted_w / 1e9 == pytest.approx(11.300016, rel=1e-6)


def test_legacy_published_areal_mass_closes_against_the_stated_tonnage(legacy_map):
    """0.240 kg/m^2 x 8.2784 km^2 = 1,986.8 t against 2,000 t stated: under one per cent."""
    implied = legacy_map.published_areal_mass_kg_per_m2 * legacy_map.capture_area_m2
    assert implied / 1000.0 == pytest.approx(1986.8, rel=1e-3)
    assert abs(implied - legacy_map.mass_boundary_kg) / legacy_map.mass_boundary_kg < 0.01


def test_legacy_rf_and_panel_heat_fluxes(legacy_map):
    """RF 3.0237 GW over 2.2698 km^2 = 1,332 W/m^2; panel waste 5.4714 GW over 2.0696 km^2."""
    assert legacy_map.rf_areal_power_w_per_m2 == pytest.approx(1332.2, rel=1e-3)
    assert legacy_map.rf_waste_heat_w_per_m2 == pytest.approx(235.1, rel=1e-3)
    assert legacy_map.panel_waste_heat_w_per_m2 == pytest.approx(2644.0, rel=1e-3)


# ---------------------------------------------------------------------------
# the requirements surface behaves as a requirements surface
# ---------------------------------------------------------------------------


def test_zero_unresolved_is_labelled_an_algebraic_ceiling(legacy_map):
    """A case with no allowance for structure is an optimistic algebraic ceiling, and says so."""
    best = legacy_map.best_case()
    assert best.is_zero_unresolved_algebraic_ceiling
    assert best.is_pure_law_derived_lower_bound  # deprecated compatibility alias
    assert best.unresolved_mass_kg == 0.0


def test_a_heavy_rf_panel_leaves_no_allowance(legacy_map):
    """At 1 kg/m^2 over 2.2698 km^2 the RF panel alone is 2,269.8 t, above the boundary."""
    heavy = [
        c
        for c in legacy_map.cases
        if c.rf_areal_mass_kg_per_m2 == 1.0 and c.unresolved_fraction == 0.0
    ]
    assert heavy
    assert all(not c.is_feasible_at_all for c in heavy)
    assert all(c.required_hcpv_specific_power_w_per_kg is None for c in heavy)


def test_allowance_falls_as_the_unresolved_allowance_rises(legacy_map):
    """Monotone by construction, checked so a sign error cannot hide."""
    same = sorted(
        (
            c
            for c in legacy_map.cases
            if c.rf_areal_mass_kg_per_m2 == 0.3 and c.reflector_areal_mass_kg_per_m2 == 0.005
        ),
        key=lambda c: c.unresolved_fraction,
    )
    allowances = [c.hcpv_allowance_kg for c in same]
    assert allowances == sorted(allowances, reverse=True)


def test_required_specific_power_rises_as_the_allowance_shrinks(legacy_map):
    """Less mass for the same 3.5573 GW means more watts per kilogram."""
    a = next(
        c
        for c in legacy_map.cases
        if c.rf_areal_mass_kg_per_m2 == 0.05
        and c.unresolved_fraction == 0.0
        and c.reflector_areal_mass_kg_per_m2 == 0.005
    )
    b = next(
        c
        for c in legacy_map.cases
        if c.rf_areal_mass_kg_per_m2 == 0.05
        and c.unresolved_fraction == 0.6
        and c.reflector_areal_mass_kg_per_m2 == 0.005
    )
    assert a.required_hcpv_specific_power_w_per_kg is not None
    assert b.required_hcpv_specific_power_w_per_kg is not None
    assert b.required_hcpv_specific_power_w_per_kg > a.required_hcpv_specific_power_w_per_kg
    # Hand-check: 2.0e6 - 0.005*8.2784e6 - 0.05*2.2698e6 = 1,845,110 kg
    assert a.hcpv_allowance_kg == pytest.approx(
        2.0e6 - 0.005 * 8.2784e6 - 0.05 * (math.pi / 4.0 * 1700.0**2), rel=1e-6
    )


def test_cell_area_may_never_be_a_mass_basis(legacy_map):
    """The optimistic mirror of the withdrawn error, refused."""
    plausible_over_cells = 0.5 * legacy_map.active_cell_area_m2
    with pytest.raises(UnresolvedValueError, match="cell area is never a mass basis"):
        assert_no_cell_area_mass_term(legacy_map, plausible_over_cells)


def test_a_real_panel_mass_passes_the_cell_area_guard(legacy_map):
    """The guard must not fire on a mass charged over the panel."""
    assert_no_cell_area_mass_term(legacy_map, 0.3 * legacy_map.panel_area_m2)


# ---------------------------------------------------------------------------
# the 2026 chain, hand-derived
# ---------------------------------------------------------------------------


def test_2026_chain_reproduces_the_published_650_mw(modern):
    """3.55 x 0.37 x 0.69 x 0.98 x 0.77 x 0.95 = 0.649710 GW against 650 MW stated."""
    m = space_solar_2026_map(modern)
    assert m.delivered_w / 1e9 == pytest.approx(0.649710, rel=1e-6)
    assert m.delivered_w == pytest.approx(6.5e8, rel=1e-3)


def test_2026_implied_mass_is_labelled_a_claim_derived_target(modern):
    """650,000 kW / 0.67 kW/kg = 970,149 kg, and it is never called validated."""
    m = space_solar_2026_map(modern)
    assert m.mass_target_kg == pytest.approx(650_000.0 / 0.67, rel=1e-12)
    assert m.mass_target_kg / 1000.0 == pytest.approx(970.15, rel=1e-4)
    assert m.mass_target_label == "MANUFACTURER_CLAIM_DERIVED_MASS_TARGET"


def test_2026_panel_area_is_not_public(modern):
    """Stated explicitly on the result, not left for a reader to infer."""
    assert space_solar_2026_map(modern).panel_area_is_public is False


def test_2026_surface_is_conditional_on_an_unsourced_diameter(modern):
    """Every row names the diameter it assumed."""
    m = space_solar_2026_map(modern)
    assert all("transmitter_diameter_m" in row for row in m.rows)
    assert len({row["transmitter_diameter_m"] for row in m.rows}) == len(m.diameters_m)


# ---------------------------------------------------------------------------
# availability and ground mass
# ---------------------------------------------------------------------------


def test_997_is_not_achievable_without_storage():
    """1 - 77/8760 = 0.99121, below 0.997. The no-storage reading is excluded."""
    ceiling = 1.0 - ECLIPSE_UMBRA_HOURS_PER_YEAR / 8760.0
    assert ceiling == pytest.approx(0.99121, rel=1e-4)
    assert ceiling < 0.997
    a1 = next(r for r in availability_readings() if r.key == "A1_whole_year_no_storage")
    assert not a1.is_achievable_without_storage
    assert "NOT ACHIEVABLE" in a1.note


def test_the_denominator_that_excludes_eclipse_needs_no_storage():
    """And the reading says what it then fails to describe."""
    a4 = next(r for r in availability_readings() if r.key == "A4_denominator_excludes_eclipse")
    assert a4.is_achievable_without_storage
    assert not a4.requires_storage
    assert "says nothing about" in a4.note


def test_storage_shortfall_is_the_difference_by_hand():
    """77.162492 - 0.003 x 8760 = 77.162492 - 26.28 = 50.882492 h/yr.

    UPDATED 12 September 2026 from 50.72, which came from a hand-rounded
    77.0 h/yr while the eclipse module computed 77.162492 h for the same
    geometry. The repository carried two umbral durations and the storage
    figures were generated from the rounded one; the computed value is now
    the single source. This is a change of INPUT, not of tolerance.
    """
    a2 = next(
        r for r in availability_readings() if r.key == "A2_whole_year_storage_covers_shortfall"
    )
    assert a2.storage_delivery_hours == pytest.approx(50.8825, rel=1e-3)


def test_storage_is_reported_as_energy_and_never_as_mass():
    """2 GW x 67.446410 min = 2.2482 GWh for one worst eclipse.

    UPDATED with the same correction: the duration was a rounded 67.3 min
    against a computed 67.446410 min.
    """
    scenarios = storage_scenarios(2.0e9)
    assert scenarios
    assert scenarios[0].single_eclipse_energy_gwh == pytest.approx(2.2482, rel=1e-3)
    assert all("UNRESOLVED" in s.note for s in scenarios)
    assert not any(hasattr(s, "storage_mass_kg") for s in scenarios)


def test_the_two_rectenna_geometries_are_kept_apart():
    """Ellipse pi x 3350 x 6500 = 68.4082 km^2; circle pi/4 x 6700^2 = 35.2565 km^2."""
    assert legacy_rectenna_area_m2() == pytest.approx(math.pi * 3350.0 * 6500.0)
    assert legacy_rectenna_area_m2() / 1e6 == pytest.approx(68.4082, rel=1e-4)
    assert space_solar_2026_rectenna_area_m2() / 1e6 == pytest.approx(35.2565, rel=1e-4)
    assert legacy_rectenna_area_m2() > space_solar_2026_rectenna_area_m2()


def test_legacy_mean_ground_density_matches_the_published_about_29(legacy_map):
    """2 GW over 68.4082 km^2 = 29.2 W/m^2 against the source's 'about 29 W/m^2'."""
    legacy_cases = [
        c for c in ground_mass_cases() if c.revision_id == "REV_2023_CASSIOPEIA_4SUN_LEGACY"
    ]
    assert legacy_cases[0].mean_ground_power_density_w_per_m2 == pytest.approx(29.2, rel=1e-2)


def test_ground_mass_is_a_product_over_a_declared_range():
    """Five areal masses x two geometries, each mass exactly sigma x A."""
    cases = ground_mass_cases()
    assert len(cases) == 10
    for c in cases:
        assert c.ground_mass_kg == pytest.approx(c.areal_mass_kg_per_m2 * c.area_m2)


# ---------------------------------------------------------------------------
# technology classes
# ---------------------------------------------------------------------------


def test_future_modelled_cannot_support_present_closure():
    """The rule that keeps a projection from reading as a capability."""
    future = [e for e in TECHNOLOGY_REGISTER if not e.may_support_present_closure]
    assert future
    with pytest.raises(ValueError, match="cannot support a claim that closure holds now"):
        assert_no_future_modelled_in(future, claim="present closure of the legacy architecture")


def test_the_guard_accepts_an_evidenced_class_and_the_register_has_none():
    """Two facts, kept separate.

    The guard still passes hardware in an evidenced class, so it is not merely
    refusing everything.  And after the 14 September 2026 reclassification no
    register entry is in such a class: every claimed qualification and every
    claimed measurement rested on a locator this audit does not hold.
    """
    evidenced = TechnologyEntry(
        key="synthetic_qualified_part",
        subsystem="HCPV",
        technology=TechnologyClass.PRESENT_QUALIFIED,
        what_exists="A part with a qualification record.",
        what_it_does_not_establish="Anything about the concentrating assembly.",
    )
    assert_no_future_modelled_in([evidenced], claim="a statement about measured hardware")

    assert [e.key for e in TECHNOLOGY_REGISTER if e.may_support_present_closure] == []


def test_astral_is_future_modelled():
    """A concept with modelled performance, named in the instruction as the example."""
    astral = next(e for e in TECHNOLOGY_REGISTER if "astral" in e.key)
    assert astral.technology is TechnologyClass.FUTURE_MODELLED
    assert not astral.may_support_present_closure


def test_caltech_work_is_unverified_background_because_no_report_was_retrieved():
    """MEASURED_RESEARCH asserted held measurements. None are held.

    The class named real measurements on real articles.  This audit retrieved
    no publication for either demonstration, so the class claimed more than the
    evidence examined here supports and was withdrawn.  That is not a finding
    that the demonstrations did not happen.
    """
    caltech = [e for e in TECHNOLOGY_REGISTER if "caltech" in e.key]
    assert len(caltech) == 2
    assert all(e.technology is TechnologyClass.UNVERIFIED_BACKGROUND for e in caltech)
    assert all(e.verification is VerificationStatus.NOT_VERIFIED_IN_THIS_AUDIT for e in caltech)
    assert all("Background description only" in e.what_exists for e in caltech)


def test_no_entry_claims_qualification_without_a_locator():
    """The rule the reclassification enforces, stated as a test.

    An entry in an evidenced class must carry a retrieved locator.  A warning
    printed beneath an unsupported qualification class does not satisfy it.
    """
    for e in TECHNOLOGY_REGISTER:
        if e.technology.may_support_present_closure:
            assert e.verification is VerificationStatus.SOURCE_BACKED, e.key


def test_source_backed_entries_name_their_locator():
    """Every source-backed entry cites a retrieved, hash-pinned or DOI-verified document.

    Includes four CSAR slide locators, the phased-array patent family, Cash (2019)
    for the conical film reflector, and the two subscale experimental demonstrations
    (Mardani et al. 2026 CASSIE array and HARRIER 2024 in DESNZ 2026).
    """
    backed = {e.key: e.classification_basis for e in TECHNOLOGY_REGISTER
              if e.verification is VerificationStatus.SOURCE_BACKED}
    assert len(backed) == 8
    for key, basis in backed.items():
        assert any(
            tok in basis
            for tok in (
                "SRC_CASH_2023_CSAR",
                "SRC_CASH_2019_ACTA",
                "SRC_DESNZ_2026_RAF036",
                "GB2563574A",
                "10.1109/JWPT.2026.3654513",
            )
        ), key
        assert "no locator" not in basis, key


def test_subscale_demonstrations_are_tracked_distinctly_from_gigawatt_closure():
    """Subscale laboratory demonstrations do not close operational gigawatt mass budgets."""
    subscale = [
        e for e in TECHNOLOGY_REGISTER
        if e.technology is TechnologyClass.SUBSCALE_EXPERIMENTALLY_DEMONSTRATED
    ]
    assert len(subscale) == 2
    assert all(e.verification is VerificationStatus.SOURCE_BACKED for e in subscale)
    assert all(not e.may_support_present_closure for e in subscale)


def test_energy_conservation_uplift_and_inclined_glp_eclipse():
    """Verify annual energy conservation uplift and circular GLP eclipse sensitivity."""
    from sbsp_closure.public_evidence.availability import (
        ECLIPSE_UMBRA_HOURS_ANGULAR_DISC,
        inclined_geosynchronous_eclipse_summary,
    )

    readings = {r.key: r for r in availability_readings()}
    a2 = readings["A2_whole_year_storage_covers_shortfall"]
    a3 = readings["A3_whole_year_storage_covers_all_eclipse"]
    assert a2.annual_energy_deficit_gwh_at_2gw == pytest.approx(101.765, abs=1e-2)
    assert a2.required_lossless_generation_uplift_pct == pytest.approx(0.5860, abs=1e-3)
    assert a3.required_lossless_generation_uplift_pct == pytest.approx(0.8887, abs=1e-3)
    assert abs(ECLIPSE_UMBRA_HOURS_ANGULAR_DISC - ECLIPSE_UMBRA_HOURS_PER_YEAR) > 0.05

    glp = {r.label: r for r in inclined_geosynchronous_eclipse_summary()}
    assert glp["GLP_frozen_node_i7p7"].umbra_hours_tan == pytest.approx(115.7517, abs=0.05)
    assert glp["GLP_frozen_node_i8p7"].umbra_hours_tan == pytest.approx(124.1905, abs=0.05)
    assert glp["inclined_opposite_node_i8p7"].umbra_hours_tan == pytest.approx(57.2346, abs=0.05)
    assert all(r.illuminated_fraction_tan < 0.997 for r in glp.values())


def test_availability_readings_below_geometric_ceiling_requires_no_storage():
    """Targets at or below the illuminated ceiling (0.99119) need no storage or uplift."""
    readings = {r.key: r for r in availability_readings(0.98)}
    a1 = readings["A1_whole_year_no_storage"]
    a2 = readings["A2_whole_year_storage_covers_shortfall"]
    assert a1.is_achievable_without_storage is True
    assert "ACHIEVABLE without storage" in a1.note
    assert a2.requires_storage is False
    assert a2.is_achievable_without_storage is True
    assert a2.storage_delivery_hours == 0.0
    assert a2.required_lossless_generation_uplift_pct == 0.0
    assert a2.annual_energy_deficit_gwh_at_2gw == 0.0

    scenarios = storage_scenarios(2.0e9, claimed_availability=0.98)
    assert [s.reading_key for s in scenarios] == ["A3_whole_year_storage_covers_all_eclipse"]
    assert scenarios[0].annual_energy_gwh > 0.0

    with pytest.raises(ValueError, match="claimed_availability"):
        availability_readings(0.0)
    with pytest.raises(ValueError, match="claimed_availability"):
        availability_readings(1.05)


def test_storage_scenarios_scope_single_pass_bound_and_a3_operational_assumption():
    """Single-pass energy is not a universal A2 bound; A3 states its charging assumption."""
    scenarios = {s.reading_key: s for s in storage_scenarios(2.0e9)}
    a2_sc = scenarios["A2_whole_year_storage_covers_shortfall"]
    a3_sc = scenarios["A3_whole_year_storage_covers_all_eclipse"]
    assert a2_sc.is_universal_capacity_lower_bound_for_reading is False
    assert "NOT a universal installed-capacity lower bound" in a2_sc.note
    assert a3_sc.is_universal_capacity_lower_bound_for_reading is True

    a3_rd = next(
        r for r in availability_readings() if r.key == "A3_whole_year_storage_covers_all_eclipse"
    )
    assert "without diverting permitted non-eclipse outages" in a3_rd.note


def test_conventional_flown_array_is_forbidden_as_a_cassiopeia_analogue():
    """Qualified hardware, and still not evidence about a 500x concentrating assembly."""
    entry = next(e for e in TECHNOLOGY_REGISTER if e.key == "conventional_flown_flexible_blanket")
    assert entry.technology is TechnologyClass.UNVERIFIED_BACKGROUND
    assert entry.forbidden_as_cassiopeia_analogue
    assert "0.15" not in entry.what_exists


#: Phrases that assert something about the world rather than about this audit.
#: A bounded four-source survey cannot establish any of them. Added
#: 15 September 2026 after an external review found two in the shipped register.
WORLD_CLAIM_PHRASES = (
    "does not exist",
    "exists anywhere",
    "no such",
    "has never been",
)

#: Claims of the form "this audit retrieved no X", each paired with the test
#: that would falsify it against the project's own pinned source manifest.
#: The patent claim WAS false when it shipped: three Cash phased-array patents
#: were hash-pinned and repository-tracked while the register said none was
#: retrieved.
ABSENCE_CLAIMS = (
    ("no patent document was retrieved", "patent"),
    ("no patent was retrieved", "patent"),
)


def _pinned_source_keys() -> tuple[str, ...]:
    """Every primary source this project has retrieved and hash-pinned."""
    import yaml

    root = pathlib.Path(__file__).resolve().parents[1]
    manifest = root / "data" / "sources" / "primary" / "MANIFEST.yaml"
    if not manifest.exists():
        return ()
    return tuple(yaml.safe_load(manifest.read_text())["sources"])


def test_no_register_entry_claims_a_fact_about_the_world():
    """A bounded survey establishes what it examined, never what exists.

    Two entries shipped asserting that a rectenna installation "does not exist"
    and that a locator does not exist "anywhere". Neither is a finding this
    audit could make.
    """
    for entry in TECHNOLOGY_REGISTER:
        haystack = f"{entry.what_exists} {entry.classification_basis}".lower()
        for phrase in WORLD_CLAIM_PHRASES:
            before, found, _after = haystack.partition(phrase)
            if not found:
                continue
            assert "previously" in before[-220:] or "reworded" in before[-220:], (
                f"{entry.key} asserts {phrase!r} about the world; state what the "
                f"sources examined here do and do not record instead"
            )


def test_no_entry_claims_an_absence_this_project_can_falsify():
    """Refuse to say a document was not retrieved when one is pinned here.

    The helical phased-array entry said no patent document was retrieved while
    GB2563574A, EP3635817B1 and CN110998976B were pinned and tracked in this
    repository's own source manifest.
    """
    pinned = _pinned_source_keys()
    if not pinned:
        pytest.skip("no primary source manifest in this checkout")
    for entry in TECHNOLOGY_REGISTER:
        basis = entry.classification_basis.lower()
        for claim, kind in ABSENCE_CLAIMS:
            start = 0
            while (hit := basis.find(claim, start)) != -1:
                start = hit + len(claim)
                # A quoted, corrected claim is allowed; a standing one is not.
                # The marker must sit in the same sentence, not anywhere in the
                # field, or any entry could evade this by mentioning a
                # correction elsewhere.
                sentence_start = max(basis.rfind(".", 0, hit), 0)
                lead = basis[sentence_start:hit]
                if "previously" in lead or "was false" in lead:
                    continue
                matches = [k for k in pinned if kind in k.lower()]
                assert not matches, (
                    f"{entry.key} claims {claim!r} while the source manifest pins "
                    f"{matches}"
                )


def test_the_patent_family_is_located_because_it_is_pinned():
    """The corrected entry cites the family the manifest actually holds."""
    entry = next(e for e in TECHNOLOGY_REGISTER if e.key == "cassiopeia_helical_phased_array")
    assert entry.verification is VerificationStatus.SOURCE_BACKED
    for identifier in ("GB2563574A", "EP3635817B1", "CN110998976B"):
        assert identifier in entry.classification_basis
    assert entry.technology is TechnologyClass.FUTURE_MODELLED, (
        "a patent specification discloses a design, never a built article"
    )


def test_every_subsystem_has_entries():
    """Both branches the instruction names are covered."""
    assert entries_for("HCPV")
    assert entries_for("RF")


def test_neither_target_may_support_present_closure(legacy, modern):
    """Neither spacecraft exists, so no value in either can say closure holds now."""
    assert not legacy.may_support_present_closure()
    assert not modern.may_support_present_closure()


# ---------------------------------------------------------------------------
# figures are deterministic
# ---------------------------------------------------------------------------


def test_svg_output_is_byte_identical_between_builds():
    """A figure that changed between runs could not be diffed or checksummed."""

    def build() -> str:
        fig = Figure(width=100.0, height=50.0, title="t")
        fig.rect(1.0, 2.0, 3.0, 4.0)
        fig.line(0.0, 0.0, 10.0, 10.0)
        fig.text(5.0, 5.0, "a & b < c")
        fig.polyline([(0.0, 0.0), (1.5, 2.5)])
        return fig.render()

    assert build() == build()


def test_svg_escapes_xml_characters():
    """An unescaped ampersand would make the figure unparseable."""
    fig = Figure(width=10.0, height=10.0, title="x")
    fig.text(0.0, 0.0, "a & b")
    assert "a &amp; b" in fig.render()


# ---------------------------------------------------------------------------
# isolation
# ---------------------------------------------------------------------------


def test_run_writes_only_under_permitted_prefixes(tmp_path):
    """The run writes strictly inside results/public_evidence/ in an isolated tree."""
    from sbsp_closure.paths import ProjectPaths
    from sbsp_closure.public_evidence.run import run_public_evidence

    result = run_public_evidence(ProjectPaths.at(tmp_path))
    for path in result.written:
        relative = path.relative_to(tmp_path).as_posix()
        assert relative.startswith("results/public_evidence/"), f"{relative} outside prefix"


def test_full_public_evidence_regeneration_is_byte_identical(tmp_path):
    """Every shipped file in results/public_evidence/ regenerates byte-for-byte identically."""
    from datetime import datetime
    import json
    import shutil
    from sbsp_closure.paths import ProjectPaths
    from sbsp_closure.public_evidence.run import run_public_evidence

    repo = Path(__file__).resolve().parents[1]
    frozen_dir = repo / "results" / "public_evidence"
    frozen_summary = json.loads((frozen_dir / "public_evidence_summary.json").read_text(encoding="utf-8"))
    (tmp_path / "results").mkdir(parents=True)
    shutil.copy2(repo / "results" / "source_blocker_matrix.csv", tmp_path / "results" / "source_blocker_matrix.csv")
    run_public_evidence(
        ProjectPaths.at(tmp_path),
        generated_at=datetime.fromisoformat(frozen_summary["generated_at"]),
    )
    regen_dir = tmp_path / "results" / "public_evidence"
    frozen_files = sorted(p.relative_to(frozen_dir).as_posix() for p in frozen_dir.rglob("*") if p.is_file())
    regen_files = sorted(p.relative_to(regen_dir).as_posix() for p in regen_dir.rglob("*") if p.is_file())
    assert frozen_files == regen_files
    assert len(frozen_files) == 22
    for rel_f in frozen_files:
        assert (frozen_dir / rel_f).read_bytes() == (regen_dir / rel_f).read_bytes(), rel_f


def test_eclipse_json_is_scoped_without_superseded_mass_scenarios():
    """The standalone eclipse JSON contains only verified geometry, no superseded mass scenarios."""
    import json

    repo = Path(__file__).resolve().parents[1]
    data = json.loads((repo / "results" / "eclipse" / "capacity_factor_closure.json").read_text(encoding="utf-8"))
    assert "eclipse" in data
    for forbidden in ("class1_reference_platform_mass_kg", "scenarios", "closes_within_boundary"):
        assert forbidden not in data


def test_run_classification_is_fixed():
    """No public-data analysis may move the controlling classification."""
    from sbsp_closure.public_evidence.run import CLOSURE_CLASSIFICATION

    assert CLOSURE_CLASSIFICATION == "DATA_LIMITED_AT_SUBSYSTEM_CLOSURE"


def test_bibliography_verification_receipt_bound_to_manuscript():
    """Bibliography receipt passes 14/14 and binds to current paper/main.tex hashes."""
    import hashlib
    import json

    repo = Path(__file__).resolve().parents[1]
    receipt = json.loads((repo / "evidence" / "BIBLIOGRAPHY_VERIFICATION.json").read_text(encoding="utf-8"))
    assert receipt["status"] == "PASS"
    assert receipt["summary"]["verified_entries"] == 14
    assert receipt["summary"]["total_entries"] == 14
    assert receipt["summary"]["error_count"] == 0
    main_bytes = (repo / "paper" / "main.tex").read_bytes()
    assert receipt["input_fingerprints"]["files"]["main.tex"] == hashlib.sha256(main_bytes).hexdigest()


def test_comparator_and_reader_reuse_nasa_rd1():
    """Exploratory comparator audit reproduces Frazer-Nash 2022, NASA RD1 reuse, and 5.8 GHz diffraction bounds."""
    import json

    repo = Path(__file__).resolve().parents[1]
    audit = json.loads(
        (repo / "results" / "comparators" / "comparator_and_rf_coupling_audit.json").read_text(encoding="utf-8")
    )
    assert audit["reader_reuse"]["second_case_NASA_OTPS_2024_RD1"]["influenced_development"] is False
    assert abs(audit["reader_reuse"]["second_case_NASA_OTPS_2024_RD1"]["delivered_peak_GW"] - 2.034896) < 1e-4
    assert audit["reader_reuse"]["unsupported_case_exceptions"]["cross_revision_mix"] == "CrossRevisionError"
    assert audit["rf_coupling"]["modern_5p8GHz_uk_groundcircle_6700m"][0]["eta_beam_opt_gaussian_bound"] < 0.60


def test_standalone_verify_all_claims_passes():
    """End-to-end verification script passes cleanly."""
    import subprocess
    import sys

    repo = Path(__file__).resolve().parents[1]
    proc = subprocess.run(
        [sys.executable, str(repo / "verify_all_claims.py")],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "OVERALL: PASS" in proc.stdout
