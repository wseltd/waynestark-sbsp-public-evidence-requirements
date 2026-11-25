"""Entry point: build every requirements map, table and figure.

Writes only under ``results/public_evidence/`` and
``evidence/PUBLIC_EVIDENCE_*``, so the frozen Class 1, Class 2 and final-
evaluation artefacts stay byte-unchanged; a test asserts it.

The run is deterministic and single-threaded.  It is closed-form arithmetic over
a few thousand cases and takes well under a second, which is why it can be run
under the CPU restriction while the heavy revision-coherent evaluations cannot.
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from ..paths import ProjectPaths
from .availability import (
    AVAILABILITY_STATUS,
    ECLIPSE_CONTACT_HOURS_ANGULAR_DISC,
    ECLIPSE_CONTACT_HOURS_TAN,
    ECLIPSE_MAX_CONTACT_MINUTES_ANGULAR_DISC,
    ECLIPSE_MAX_CONTACT_MINUTES_TAN,
    ECLIPSE_MAX_UMBRA_MINUTES,
    ECLIPSE_MAX_UMBRA_MINUTES_ANGULAR_DISC,
    ECLIPSE_UMBRA_HOURS_ANGULAR_DISC,
    ECLIPSE_UMBRA_HOURS_PER_YEAR,
    availability_readings,
    ground_mass_cases,
    inclined_geosynchronous_eclipse_summary,
    storage_scenarios,
)
from .closure_map import (
    UNRESOLVED_TERMS,
    LegacyClosureMap,
    SpaceSolar2026Map,
    legacy_closure_map,
    space_solar_2026_map,
)
from .manuscript import (
    PRINCIPAL_CONCLUSION,
    SAFE_WORDING,
    build_figures,
    build_tables,
    write_tables,
)
from .targets import ArchitectureTarget, legacy_target, space_solar_2026_target
from .technology import TECHNOLOGY_REGISTER

__all__ = ["PublicEvidenceRun", "run_public_evidence"]

RESULTS_SUBDIR = "public_evidence"
FIGURES_SUBDIR = "figures"
TABLES_SUBDIR = "tables"

#: The controlling classification. Fixed, not computed: no public-data analysis
#: may move it, because the blocking gap is an absence of published data rather
#: than a quantity this package could evaluate.
#:
#: What it rests on, stated so that it cannot be confused with the technology
#: register: (1) the bounded five-source survey, none of whose members
#: enumerates what the stated mass boundary includes; (2) the absence of any
#: subsystem mass ledger behind the published whole-satellite areal mass. It
#: does NOT rest on, and is not moved by, any entry's technology class. The
#: 14 September 2026 reclassification changed seven classes and left this
#: constant untouched, as it must.
CLOSURE_CLASSIFICATION = "DATA_LIMITED_AT_SUBSYSTEM_CLOSURE"

#: The two conflicting legacy transmitter diameters. Both are evaluated; neither
#: is selected, because both are published by 2021 documents of equal standing.
LEGACY_TRANSMITTER_DIAMETERS_M: tuple[float, ...] = (1600.0, 1700.0)


@dataclass(frozen=True, slots=True)
class PublicEvidenceRun:
    """Everything one run produces."""

    legacy: ArchitectureTarget
    modern: ArchitectureTarget
    legacy_maps: dict[float, LegacyClosureMap]
    modern_map: SpaceSolar2026Map
    classification: str
    written: tuple[Path, ...]


def _write_legacy_cases(maps: dict[float, LegacyClosureMap], path: Path) -> None:
    """Write every legacy requirements case."""
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "transmitter_diameter_m",
                "reflector_areal_mass_kg_per_m2",
                "rf_areal_mass_kg_per_m2",
                "unresolved_fraction",
                "unresolved_mass_kg",
                "reflector_mass_kg",
                "rf_mass_kg",
                "hcpv_allowance_kg",
                "hcpv_allowance_areal_kg_per_m2",
                "required_hcpv_specific_power_w_per_kg",
                "is_zero_unresolved_algebraic_ceiling",
                "is_pure_law_derived_lower_bound",
                "is_feasible_at_all",
            ]
        )
        for diameter, m in sorted(maps.items()):
            for c in m.cases:
                writer.writerow(
                    [
                        f"{diameter:.0f}",
                        f"{c.reflector_areal_mass_kg_per_m2:g}",
                        f"{c.rf_areal_mass_kg_per_m2:g}",
                        f"{c.unresolved_fraction:g}",
                        f"{c.unresolved_mass_kg:.3f}",
                        f"{c.reflector_mass_kg:.3f}",
                        f"{c.rf_mass_kg:.3f}",
                        f"{c.hcpv_allowance_kg:.3f}",
                        f"{c.hcpv_allowance_areal_kg_per_m2:.6f}",
                        (
                            ""
                            if c.required_hcpv_specific_power_w_per_kg is None
                            else f"{c.required_hcpv_specific_power_w_per_kg:.3f}"
                        ),
                        c.is_zero_unresolved_algebraic_ceiling,
                        c.is_pure_law_derived_lower_bound,
                        c.is_feasible_at_all,
                    ]
                )


def _write_modern_rows(m: SpaceSolar2026Map, path: Path) -> None:
    """Write every 2026 conditional row."""
    with path.open("w", newline="") as handle:
        fields = list(m.rows[0])
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in m.rows:
            writer.writerow({k: f"{v:.6f}" for k, v in row.items()})


def _write_availability(path: Path) -> None:
    """Write the availability readings and their storage requirements."""
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "reading",
                "denominator",
                "interpretation",
                "implied_outage_hours_per_year",
                "requires_storage",
                "storage_delivery_hours_per_year",
                "achievable_without_storage",
                "note",
            ]
        )
        for r in availability_readings():
            writer.writerow(
                [
                    r.key,
                    r.denominator,
                    r.interpretation,
                    ""
                    if r.implied_outage_hours_per_year is None
                    else f"{r.implied_outage_hours_per_year:.3f}",
                    r.requires_storage,
                    "" if r.storage_delivery_hours is None else f"{r.storage_delivery_hours:.3f}",
                    r.is_achievable_without_storage,
                    r.note,
                ]
            )


def _write_storage(path: Path) -> None:
    """Write storage energy scenarios for both delivered powers."""
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "revision",
                "reading",
                "delivered_power_w",
                "single_eclipse_energy_gwh",
                "annual_energy_gwh",
                "is_universal_capacity_lower_bound_for_reading",
                "note",
            ]
        )
        for revision, power in (
            ("REV_2023_CASSIOPEIA_4SUN_LEGACY", 2.0e9),
            ("REV_2026_SPACE_SOLAR_650", 6.5e8),
        ):
            for s in storage_scenarios(power):
                writer.writerow(
                    [
                        revision,
                        s.reading_key,
                        f"{s.delivered_power_w:.0f}",
                        f"{s.single_eclipse_energy_gwh:.4f}",
                        f"{s.annual_energy_gwh:.3f}",
                        s.is_universal_capacity_lower_bound_for_reading,
                        s.note,
                    ]
                )


def _write_ground_mass(path: Path) -> None:
    """Write the ground-mass sensitivity, both geometries kept apart."""
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "revision",
                "geometry",
                "area_m2",
                "areal_mass_kg_per_m2",
                "ground_mass_kg",
                "ground_mass_t",
                "delivered_power_w",
                "mean_ground_power_density_w_per_m2",
            ]
        )
        for c in ground_mass_cases():
            writer.writerow(
                [
                    c.revision_id,
                    c.geometry,
                    f"{c.area_m2:.1f}",
                    f"{c.areal_mass_kg_per_m2:g}",
                    f"{c.ground_mass_kg:.1f}",
                    f"{c.ground_mass_kg / 1000.0:.1f}",
                    f"{c.delivered_power_w:.0f}",
                    f"{c.mean_ground_power_density_w_per_m2:.2f}",
                ]
            )


def _write_technology(path: Path) -> None:
    """Write the technology-evidence classification."""
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "key",
                "subsystem",
                "technology_class",
                "verification_status",
                "may_support_present_closure",
                "forbidden_as_cassiopeia_analogue",
                "what_exists",
                "what_it_does_not_establish",
                "classification_basis",
            ]
        )
        for e in TECHNOLOGY_REGISTER:
            writer.writerow(
                [
                    e.key,
                    e.subsystem,
                    e.technology.value,
                    e.verification.value,
                    e.may_support_present_closure,
                    e.forbidden_as_cassiopeia_analogue,
                    e.what_exists,
                    e.what_it_does_not_establish,
                    e.classification_basis,
                ]
            )


def _write_public_values(
    legacy: ArchitectureTarget, modern: ArchitectureTarget, path: Path
) -> None:
    """Write every public value with its provenance. Blanks stay blank."""
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "revision",
                "key",
                "value",
                "display_value",
                "conflicting_values",
                "unit",
                "provenance",
                "technology_class",
                "source_id",
                "locator",
                "note",
            ]
        )
        for target in (legacy, modern):
            for key in sorted(target.values):
                v = target.values[key]
                writer.writerow(
                    [
                        target.revision_id,
                        key,
                        "" if v.value is None else f"{v.value:g}",
                        v.display_value,
                        ";".join(f"{c:g}" for c in v.conflicting_values),
                        v.unit,
                        v.provenance.value,
                        v.technology.value if v.technology else "",
                        v.source_id,
                        v.locator,
                        v.note,
                    ]
                )


def run_public_evidence(
    paths: ProjectPaths, *, generated_at: datetime | None = None
) -> PublicEvidenceRun:
    """Build every map, table and figure, and write them.

    Args:
        paths: Resolved project paths.
        generated_at: Timestamp for the summary artefact.

    Returns:
        The run, with the paths written.
    """
    stamp = generated_at if generated_at is not None else datetime.now(UTC)
    legacy = legacy_target()
    modern = space_solar_2026_target()

    legacy_maps = {
        d: legacy_closure_map(legacy, transmitter_diameter_m=d)
        for d in LEGACY_TRANSMITTER_DIAMETERS_M
    }
    modern_map = space_solar_2026_map(modern)

    results = paths.results_dir / RESULTS_SUBDIR
    tables_dir = results / TABLES_SUBDIR
    figures_dir = results / FIGURES_SUBDIR
    results.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []

    blocker_path = paths.results_dir / "source_blocker_matrix.csv"
    blocker_rows: list[dict[str, str]] = []
    if blocker_path.is_file():
        with blocker_path.open() as handle:
            blocker_rows = list(csv.DictReader(handle))

    tables = build_tables(
        legacy_target=legacy,
        modern_target=modern,
        legacy_maps=legacy_maps,
        modern_map=modern_map,
        blocker_rows=blocker_rows,
    )
    written.extend(write_tables(tables, tables_dir))
    markdown = "\n\n".join(t.to_markdown() for t in tables)
    md_path = tables_dir / "ALL_TABLES.md"
    md_path.write_text(markdown + "\n")
    written.append(md_path)

    figures = build_figures(legacy_map=legacy_maps[1700.0], modern_map=modern_map)
    for stem, figure in sorted(figures.items()):
        path = figures_dir / f"{stem}.svg"
        path.write_text(figure.render())
        written.append(path)

    for name, writer_fn in (
        ("legacy_closure_cases.csv", lambda p: _write_legacy_cases(legacy_maps, p)),
        ("space_solar_2026_conditional.csv", lambda p: _write_modern_rows(modern_map, p)),
        ("availability_readings.csv", _write_availability),
        ("storage_scenarios.csv", _write_storage),
        ("ground_mass_sensitivity.csv", _write_ground_mass),
        ("technology_evidence.csv", _write_technology),
        ("public_values.csv", lambda p: _write_public_values(legacy, modern, p)),
    ):
        path = results / name
        writer_fn(path)
        written.append(path)

    best_1700 = legacy_maps[1700.0].best_case()
    readings_by_key = {r.key: r for r in availability_readings()}
    glp_rows = inclined_geosynchronous_eclipse_summary()
    summary = {
        "generated_at": stamp.isoformat(),
        "closure_classification": CLOSURE_CLASSIFICATION,
        "principal_conclusion": PRINCIPAL_CONCLUSION,
        "safe_wording": SAFE_WORDING,
        "availability_status": AVAILABILITY_STATUS,
        "eclipse_umbra_hours_per_year": ECLIPSE_UMBRA_HOURS_PER_YEAR,
        "eclipse_max_umbra_minutes": ECLIPSE_MAX_UMBRA_MINUTES,
        "eclipse_model_form_comparison": {
            "primary_tan_alpha": {
                "umbra_hours_per_year": ECLIPSE_UMBRA_HOURS_PER_YEAR,
                "max_umbra_minutes": ECLIPSE_MAX_UMBRA_MINUTES,
                "contact_hours_per_year": ECLIPSE_CONTACT_HOURS_TAN,
                "max_contact_minutes": ECLIPSE_MAX_CONTACT_MINUTES_TAN,
            },
            "apparent_angular_disc": {
                "umbra_hours_per_year": ECLIPSE_UMBRA_HOURS_ANGULAR_DISC,
                "max_umbra_minutes": ECLIPSE_MAX_UMBRA_MINUTES_ANGULAR_DISC,
                "contact_hours_per_year": ECLIPSE_CONTACT_HOURS_ANGULAR_DISC,
                "max_contact_minutes": ECLIPSE_MAX_CONTACT_MINUTES_ANGULAR_DISC,
            },
            "umbra_hours_delta": abs(
                ECLIPSE_UMBRA_HOURS_ANGULAR_DISC - ECLIPSE_UMBRA_HOURS_PER_YEAR
            ),
            "quadrature_convergence_bound_hours": 5.0e-5,
        },
        "inclined_glp_eclipse_summary": [
            {
                "label": row.label,
                "inclination_deg": row.inclination_deg,
                "ascending_node_deg": row.ascending_node_deg,
                "ecliptic_inclination_psi_deg": row.ecliptic_inclination_psi_deg,
                "umbra_hours_tan": row.umbra_hours_tan,
                "umbra_hours_angular_disc": row.umbra_hours_angular_disc,
                "illuminated_fraction_tan": row.illuminated_fraction_tan,
            }
            for row in glp_rows
        ],
        "energy_conservation_requirements_2gw": {
            "A2_annual_deficit_gwh": readings_by_key[
                "A2_whole_year_storage_covers_shortfall"
            ].annual_energy_deficit_gwh_at_2gw,
            "A2_lossless_generation_uplift_pct": readings_by_key[
                "A2_whole_year_storage_covers_shortfall"
            ].required_lossless_generation_uplift_pct,
            "A3_annual_deficit_gwh": readings_by_key[
                "A3_whole_year_storage_covers_all_eclipse"
            ].annual_energy_deficit_gwh_at_2gw,
            "A3_lossless_generation_uplift_pct": readings_by_key[
                "A3_whole_year_storage_covers_all_eclipse"
            ].required_lossless_generation_uplift_pct,
            "A3_uplift_operational_assumption": (
                "Assumes continuous rated delivery across all illuminated hours without "
                "diverting permitted non-eclipse outages (26.28 h/yr) to storage charging."
            ),
            "single_maximum_pass_bound_scope": (
                "2.248 GWh (legacy) and 0.731 GWh (2026) apply strictly to uninterrupted "
                "delivery across a single maximum umbral pass (67.4464 min) and are not "
                "universal installed-capacity lower bounds under A2 when permitted outages "
                "are distributed across eclipses."
            ),
        },
        "cash_2019_glp_table2_reference": {
            "source": "Cash (2019), Acta Astronautica 159:170-178, Table 2 (p. 177)",
            "sha256": "d90fcc4b7ac3135cededfa12bf3200a2cb00d8c3923cafb83f9cf455ccef7891",
            "variants": [
                {
                    "insolation": "1-sun",
                    "reflector": "Planar (quadrant)",
                    "power_mw_ac": 1070.0,
                    "mass_t": 1350.0,
                    "specific_power_kw_per_kg": 1070.0 / 1350.0,
                },
                {
                    "insolation": "2-sun",
                    "reflector": "Planar (full)",
                    "power_mw_ac": 1470.0,
                    "mass_t": 1770.0,
                    "specific_power_kw_per_kg": 1470.0 / 1770.0,
                },
                {
                    "insolation": "4-sun",
                    "reflector": "SSSC",
                    "power_mw_ac": 2050.0,
                    "mass_t": 2010.0,
                    "specific_power_kw_per_kg": 2050.0 / 2010.0,
                },
            ],
        },
        "unresolved_terms_in_m_unresolved": list(UNRESOLVED_TERMS),
        "withdrawn": {
            "value_t": 2381.1,
            "status": "WITHDRAWN as a CASSIOPeiA result; not revived",
            "what_it_still_describes": (
                "the flat, unconcentrated architecture the withdrawn model actually calculated"
            ),
        },
        "legacy": {
            "revision_id": legacy.revision_id,
            "capture_area_m2": legacy_maps[1700.0].capture_area_m2,
            "panel_area_m2": legacy_maps[1700.0].panel_area_m2,
            "active_cell_area_m2": legacy_maps[1700.0].active_cell_area_m2,
            "active_cell_area_is_never_a_mass_basis": True,
            "budget_areal_mass_kg_per_m2": legacy_maps[1700.0].budget_areal_mass_kg_per_m2,
            "published_areal_mass_kg_per_m2": (legacy_maps[1700.0].published_areal_mass_kg_per_m2),
            "transmitter_diameters_evaluated_m": list(LEGACY_TRANSMITTER_DIAMETERS_M),
            "unresolved_keys": list(legacy.unresolved_keys()),
            "best_case_algebraic_ceiling": {
                "label": best_1700.label,
                "hcpv_allowance_kg": best_1700.hcpv_allowance_kg,
                "hcpv_allowance_areal_kg_per_m2": best_1700.hcpv_allowance_areal_kg_per_m2,
                "required_hcpv_specific_power_w_per_kg": (
                    best_1700.required_hcpv_specific_power_w_per_kg
                ),
                "is_zero_unresolved_algebraic_ceiling": (
                    best_1700.is_zero_unresolved_algebraic_ceiling
                ),
                "interpretation_note": (
                    "Optimistic algebraic ceiling at M_unresolved = 0 for D_RF = 1,700 m "
                    "and sigma_refl = 0.005 kg/m^2; not an engineering allowance or a "
                    "law-derived proof of physical unattainability."
                ),
            },
            "rf_areal_power_w_per_m2": legacy_maps[1700.0].rf_areal_power_w_per_m2,
            "rf_waste_heat_w_per_m2": legacy_maps[1700.0].rf_waste_heat_w_per_m2,
            "panel_waste_heat_w_per_m2": legacy_maps[1700.0].panel_waste_heat_w_per_m2,
        },
        "space_solar_2026": {
            "revision_id": modern.revision_id,
            "mass_target_kg": modern_map.mass_target_kg,
            "mass_target_label": modern_map.mass_target_label,
            "delivered_w": modern_map.delivered_w,
            "capture_area_m2": modern_map.capture_area_m2,
            "panel_area_is_public": modern_map.panel_area_is_public,
            "transmitter_diameter_is_public": False,
            "unresolved_keys": list(modern.unresolved_keys()),
        },
        "neither_target_may_support_present_closure": {
            "legacy": legacy.may_support_present_closure(),
            "space_solar_2026": modern.may_support_present_closure(),
        },
    }
    summary_path = results / "public_evidence_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    written.append(summary_path)

    return PublicEvidenceRun(
        legacy=legacy,
        modern=modern,
        legacy_maps=legacy_maps,
        modern_map=modern_map,
        classification=CLOSURE_CLASSIFICATION,
        written=tuple(written),
    )
