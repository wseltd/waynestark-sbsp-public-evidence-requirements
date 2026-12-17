#!/usr/bin/env python3
"""Independent standalone verification runner for waynestark-sbsp-public-evidence-requirements (v1.5.0)."""
from __future__ import annotations

from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
import math
from pathlib import Path
import shutil
import sys
import tempfile

REPO = Path(__file__).resolve().parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

from sbsp_closure.paths import ProjectPaths  # noqa: E402
from sbsp_closure.public_evidence.availability import (  # noqa: E402
    availability_readings,
    inclined_geosynchronous_eclipse_summary,
    storage_scenarios,
)
from sbsp_closure.public_evidence.closure_map import legacy_closure_map, space_solar_2026_map  # noqa: E402
from sbsp_closure.public_evidence.run import run_public_evidence  # noqa: E402
from sbsp_closure.public_evidence.targets import legacy_target, space_solar_2026_target  # noqa: E402


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _integrate_geo_eclipse(sign: int, n: int, mode: str = "tan") -> tuple[float, float]:
    r_e, r_geo = 6378.137, 42164.169
    alpha = math.radians(0.26667)
    if mode == "tan":
        rho = (r_e + sign * r_geo * math.tan(alpha)) / r_geo
        theta0 = math.asin(rho)
    else:
        theta0 = math.asin(r_e / r_geo) + sign * alpha
        rho = math.sin(theta0)
    eps = math.sin(math.radians(23.4393))
    limit = math.asin(rho / eps)

    def f(t: float) -> float:
        if t == math.pi / 2.0:
            return 0.0
        lam = limit * math.sin(t)
        cosdec = math.sqrt(1.0 - (eps * math.sin(lam)) ** 2)
        hour_angle = math.acos(min(1.0, math.sqrt(1.0 - rho * rho) / cosdec))
        return hour_angle * limit * math.cos(t)

    h = (math.pi / 2.0) / n
    s = f(0.0) + f(math.pi / 2.0) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, n))
    annual_h = 48.0 * 365.2422 / (math.pi**2) * s * h / 3.0
    max_min = 1440.0 * theta0 / math.pi
    return annual_h, max_min


def main() -> int:
    # 1. Verify MANIFEST.sha256 cryptographic integrity across all tracked files
    man = REPO / "MANIFEST.sha256"
    checked = 0
    for line in man.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        exp, rel = line.split(None, 1)
        fp = REPO / rel.strip()
        assert fp.is_file() and _sha256(fp) == exp.lower(), f"Manifest mismatch: {rel}"
        checked += 1

    # 2. Independent legacy power-chain, capture-area floor, ceiling & Table 2 conventional rounding
    q_rect = 1365.0 * 0.799 * 0.394 * 0.85 * 0.82 * 0.85
    assert abs(q_rect - 254.5818020655) < 1e-8
    a_floor = 2.0e9 / q_rect
    assert abs(a_floor - 7856021.0658) < 1e-3
    a_cap = 8278400.0
    eta_dc_grid = 2.0e9 / (a_cap * q_rect)
    assert abs(eta_dc_grid - 0.948978192) < 1e-8
    pv_w = a_cap * 1365.0 * 0.799 * 0.394
    res_kg = 2_000_000.0 - a_cap * 0.005 - math.pi * (1700.0 / 2.0) ** 2 * 0.05
    assert abs(res_kg - 1845117.9654) < 1e-3
    assert abs(res_kg / (a_cap / 4.0) - 0.891533613) < 1e-6
    assert abs(pv_w / res_kg / 1000.0 - 1.92795957) < 1e-5
    res_030 = 2_000_000.0 - a_cap * 0.005 - math.pi * (1700.0 / 2.0) ** 2 * 0.30
    areal_030 = res_030 / (a_cap / 4.0)
    assert str(Decimal(repr(areal_030)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)) == "0.6174"

    # 3. Verify all 392 legacy rows and all 294 2026 rows + 2-way tied max at 15.171585 kW/kg
    tied_2026 = []
    for rel, modern, tol in (
        ("results/public_evidence/legacy_closure_cases.csv", False, 0.000501),
        ("results/public_evidence/space_solar_2026_conditional.csv", True, 0.000000501),
    ):
        with (REPO / rel).open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        assert len(rows) == (294 if modern else 392), f"Unexpected row count in {rel}: {len(rows)}"
        for row in rows:
            r = {k: float(v) for k, v in row.items() if v not in ("True", "False", "")}
            mass = 650_000.0 / 0.67 if modern else 2_000_000.0
            rem = mass * (1.0 - r["unresolved_fraction"]) - math.pi * (r["transmitter_diameter_m"] / 2.0) ** 2 * r["rf_areal_mass_kg_per_m2"]
            if not modern:
                rem -= a_cap * r["reflector_areal_mass_kg_per_m2"]
            key = "hcpv_and_remainder_allowance_kg" if modern else "hcpv_allowance_kg"
            assert abs(rem - r[key]) < tol, f"Mass mismatch in {rel}"
            if rem > 0:
                pp = 1.3135e9 if modern else pv_w
                assert abs(pp / rem - r["required_hcpv_specific_power_w_per_kg"]) < tol
                if modern and r["unresolved_fraction"] == 0.0 and abs(pp / rem / 1000.0 - 15.171585) < 1e-4:
                    tied_2026.append((int(r["transmitter_diameter_m"]), r["rf_areal_mass_kg_per_m2"]))
            if not modern:
                assert abs(rem / (a_cap / 4.0) - r["hcpv_allowance_areal_kg_per_m2"]) < 0.000000501
    assert sorted(tied_2026) == [(750, 2.0), (1500, 0.5)], f"Unexpected 2026 max ties: {tied_2026}"

    # 4. Verify live Python package execution agrees with frozen summary & Cash (2019) Table 2
    leg_map = legacy_closure_map(legacy_target(), transmitter_diameter_m=1700.0)
    mod_map = space_solar_2026_map(space_solar_2026_target())
    assert abs(leg_map.best_case().hcpv_allowance_kg - res_kg) < 1e-6
    assert leg_map.best_case().is_zero_unresolved_algebraic_ceiling is True
    assert abs(mod_map.delivered_w - 649_710_034.05) < 1.0
    assert abs((1.3135e9 / mod_map.mass_target_kg) / 1000.0 - 1.3539153846) < 1e-7
    assert abs(1070.0 / 1350.0 - 0.7925926) < 1e-5
    assert abs(1470.0 / 1770.0 - 0.8305085) < 1e-5
    assert abs(2050.0 / 2010.0 - 1.0199005) < 1e-5

    # 5. Verify scoped eclipse JSON (no superseded exploratory mass scenarios) + independent quadrature
    ec_doc = json.loads((REPO / "results/eclipse/capacity_factor_closure.json").read_text(encoding="utf-8"))
    for forbidden in ("class1_reference_platform_mass_kg", "scenarios", "closes_within_boundary"):
        assert forbidden not in ec_doc, f"Superseded exploratory key {forbidden!r} leaked into eclipse JSON"
    ec = ec_doc["eclipse"]
    for sign, label in ((-1, "umbral"), (1, "first_to_last_contact")):
        ann, mx = _integrate_geo_eclipse(sign, 4000, "tan")
        ann_c, _ = _integrate_geo_eclipse(sign, 2000, "tan")
        assert abs(ann - ec["annual_outage_hours_" + label]) < 5e-5
        assert abs(ann - ann_c) < 5e-5
        assert abs(mx - ec["longest_pass_minutes_" + label]) < 1e-4
    ann_ang, mx_ang = _integrate_geo_eclipse(-1, 4000, "angular_disc")
    assert abs(ann_ang - 77.218529) < 1e-4
    assert abs(mx_ang - 67.470491) < 1e-4
    glp = {r.label: r for r in inclined_geosynchronous_eclipse_summary()}
    assert abs(glp["GLP_frozen_node_i7p7"].umbra_hours_tan - 115.7517) < 1e-2
    assert abs(glp["GLP_frozen_node_i8p7"].umbra_hours_tan - 124.1905) < 1e-2
    assert abs(glp["inclined_opposite_node_i8p7"].umbra_hours_tan - 57.2346) < 1e-2

    # 6. Verify 48-entry parameter ledger and 16-entry technology register counts
    with (REPO / "results/public_evidence/public_values.csv").open(encoding="utf-8") as fh:
        pv_rows = list(csv.DictReader(fh))
    assert len(pv_rows) == 48
    pv_prov = Counter(r["provenance"] for r in pv_rows)
    assert pv_prov["UNRESOLVED"] == 18 and pv_prov["CONFLICTING_PUBLIC_VALUES"] == 2

    with (REPO / "results/public_evidence/technology_evidence.csv").open(encoding="utf-8") as fh:
        te_rows = list(csv.DictReader(fh))
    assert len(te_rows) == 16
    te_cls = Counter(r["technology_class"] for r in te_rows)
    assert te_cls == {
        "FUTURE_MODELLED": 8,
        "UNVERIFIED_BACKGROUND": 5,
        "NAMED_IN_SOURCE": 1,
        "SUBSCALE_EXPERIMENTALLY_DEMONSTRATED": 2,
    }

    # 7. Verify availability readings (0.997 & below-ceiling 0.98), uplifts & single-pass scope
    readings = {r.key: r for r in availability_readings()}
    assert readings["A1_whole_year_no_storage"].is_achievable_without_storage is False
    a2 = readings["A2_whole_year_storage_covers_shortfall"]
    a3 = readings["A3_whole_year_storage_covers_all_eclipse"]
    assert abs(a2.annual_energy_deficit_gwh_at_2gw - 101.765) < 1e-2
    assert abs(a2.required_lossless_generation_uplift_pct - 0.5860) < 1e-3
    assert abs(a3.required_lossless_generation_uplift_pct - 0.8887) < 1e-3
    assert "without diverting permitted non-eclipse outages" in a3.note

    readings_98 = {r.key: r for r in availability_readings(0.98)}
    assert readings_98["A1_whole_year_no_storage"].is_achievable_without_storage is True
    assert readings_98["A2_whole_year_storage_covers_shortfall"].requires_storage is False
    assert readings_98["A2_whole_year_storage_covers_shortfall"].storage_delivery_hours == 0.0
    assert all(s.annual_energy_gwh > 0.0 for s in storage_scenarios(2.0e9, claimed_availability=0.98))

    st_leg = {s.reading_key: s for s in storage_scenarios(2.0e9)}
    st_mod = {s.reading_key: s for s in storage_scenarios(6.5e8)}
    assert abs(st_leg["A2_whole_year_storage_covers_shortfall"].single_eclipse_energy_gwh - 2.2482) < 1e-4
    assert abs(st_mod["A2_whole_year_storage_covers_shortfall"].single_eclipse_energy_gwh - 0.7307) < 1e-4
    assert st_leg["A2_whole_year_storage_covers_shortfall"].is_universal_capacity_lower_bound_for_reading is False
    assert st_leg["A3_whole_year_storage_covers_all_eclipse"].is_universal_capacity_lower_bound_for_reading is True

    # 8. Verify 100% byte-for-byte regeneration across ALL files in results/public_evidence/
    frozen_dir = REPO / "results/public_evidence"
    frozen_summary = json.loads((frozen_dir / "public_evidence_summary.json").read_text(encoding="utf-8"))
    frozen_stamp = datetime.fromisoformat(frozen_summary["generated_at"])
    with tempfile.TemporaryDirectory(prefix="sbsp-regen-verify-") as td:
        tmp_root = Path(td)
        (tmp_root / "results").mkdir(parents=True)
        shutil.copy2(
            REPO / "results/source_blocker_matrix.csv",
            tmp_root / "results/source_blocker_matrix.csv",
        )
        run_public_evidence(ProjectPaths.at(tmp_root), generated_at=frozen_stamp)
        regen_dir = tmp_root / "results/public_evidence"
        frozen_files = sorted(p.relative_to(frozen_dir).as_posix() for p in frozen_dir.rglob("*") if p.is_file())
        regen_files = sorted(p.relative_to(regen_dir).as_posix() for p in regen_dir.rglob("*") if p.is_file())
        assert frozen_files == regen_files, f"Regenerated file list mismatch: {set(frozen_files) ^ set(regen_files)}"
        for rel_f in frozen_files:
            assert (frozen_dir / rel_f).read_bytes() == (regen_dir / rel_f).read_bytes(), (
                f"Byte mismatch on regenerated artefact: results/public_evidence/{rel_f}"
            )

    # 9. Verify hash-bound bibliography verification receipt matches current paper/main.tex
    bib_receipt = json.loads((REPO / "evidence/BIBLIOGRAPHY_VERIFICATION.json").read_text(encoding="utf-8"))
    assert bib_receipt["status"] == "PASS", f"Bibliography receipt status != PASS: {bib_receipt['status']}"
    assert bib_receipt["summary"]["verified_entries"] == bib_receipt["summary"]["total_entries"] == 14
    assert bib_receipt["summary"]["error_count"] == 0 and bib_receipt["summary"]["warning_count"] == 0
    main_tex_bytes = (REPO / "paper/main.tex").read_bytes()
    assert bib_receipt["input_fingerprints"]["files"]["main.tex"] == hashlib.sha256(main_tex_bytes).hexdigest(), (
        "paper/main.tex SHA-256 drifted from evidence/BIBLIOGRAPHY_VERIFICATION.json"
    )
    main_tex_text = main_tex_bytes.decode("utf-8")
    bib_start = main_tex_text.index("\\begin{thebibliography}")
    bib_end = main_tex_text.index("\\end{thebibliography}") + len("\\end{thebibliography}")
    bib_block_sha = hashlib.sha256(main_tex_text[bib_start:bib_end].strip().encode("utf-8")).hexdigest()
    assert bib_receipt["input_fingerprints"]["bibliography_block_sha256"] == bib_block_sha, (
        "paper/main.tex bibliography block drifted from evidence/BIBLIOGRAPHY_VERIFICATION.json"
    )

    # 10. Verify exploratory comparator, RF-diffraction, penumbra/storage & reader-reuse audit record
    comp = json.loads((REPO / "results/comparators/comparator_and_rf_coupling_audit.json").read_text(encoding="utf-8"))
    fn22 = comp["comparators_and_geometry"]["external_comparators"]["FN2022_Table3_1_CASSIOPeiA_2sun"]
    assert abs(sum(fn22["subsystems_t"].values()) - 2064.2) < 1e-6
    assert abs(fn22["grid_specific_power_kW_kg"] - 1440.0 / 2064.2) < 1e-9
    rd1 = comp["comparators_and_geometry"]["external_comparators"]["NASA_OTPS_2024_RD1"]
    assert abs(rd1["total_mass_t"] - 5852.0) < 1e-6 and abs(rd1["non_power_mass_share"] - 0.50) < 1e-9
    rf_uk_500 = comp["rf_coupling"]["modern_5p8GHz_uk_groundcircle_6700m"][0]
    assert rf_uk_500["Dt_m"] == 500.0 and rf_uk_500["eta_beam_opt_gaussian_bound"] < 0.60
    assert abs(comp["penumbra_and_storage"]["equatorial_GEO"]["effective_penumbra_loss_h_8760"] - 82.21) < 0.05
    assert comp["reader_reuse"]["unsupported_case_exceptions"]["cross_revision_mix"] == "CrossRevisionError"
    assert abs(comp["reader_reuse"]["second_case_NASA_OTPS_2024_RD1"]["delivered_peak_GW"] - 2.034896) < 1e-4

    print(
        f"[PASS] manifest={checked} files | regen={len(frozen_files)}/{len(frozen_files)} byte-identical | "
        f"legacy=392 rows | 2026=294 rows (2-way tie verified) | ceiling={res_kg/1000:.1f} t (1.93 kW/kg, tbl2=0.6174) | "
        f"2026_floor=1.3539 kW/kg | umbra=77.1625/77.2185 h/yr (penumbra=82.21 h/yr; GLP=115.75-124.19 h/yr) | "
        f"uplift=+0.586%/+0.889% | ledger=48 | tech=16 | bib=14/14 PASS | comparators+RF+reuse PASS"
    )
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
