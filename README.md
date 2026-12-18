# waynestark-sbsp-public-evidence-requirements

Standalone open-source reproducibility repository for the technical note and reproducible evidence synthesis:

> **Public-Evidence Requirements Maps for Two Microwave Space-Based Solar Power Architectures: A Technical Note and Reproducible Evidence Synthesis**  
> Onur A. W. Aydogan — Waynestark Enterprises Limited  
> Release: `v1.5.0` (see `CHANGELOG.md` and `CITATION.cff`)

## Purpose and Scope
This repository provides a transparent, fail-closed **conditional screening benchmark and public-evidence synthesis** for gigawatt-scale microwave space-based solar power (SBSP) claims. Rather than predicting spacecraft mass from assumed inputs, it algebraically inverts published aggregate power and mass boundaries into conditional subsystem requirements maps, benchmarks them against NASA's 2024 OTPS assessment (`Report ID 20230018600`), Thales Alenia Space's ESA SOLARIS summary (via DESNZ 2026 Table 1), and Frazer-Nash's 2022 ESA cost-benefit report (Table 3-1), and tests microwave diffraction coupling and annual eclipse energy conservation.

Contents:
- **Manuscript and Supplementary Material:** [`paper/SBSP_Public_Evidence_Requirements_Maps.pdf`](paper/SBSP_Public_Evidence_Requirements_Maps.pdf), [`paper/SBSP_Supplementary_Material.pdf`](paper/SBSP_Supplementary_Material.pdf), LaTeX sources (`paper/main.tex`, `paper/supplement.tex`, `paper/main.bbl`), metadata (`paper/metadata.yaml`), and `paper/figures/legacy_allowance.pdf`.
- **Fail-Closed Python Package (`src/sbsp_closure/public_evidence/`):** revision-isolated `ArchitectureTarget` definitions (`CrossRevisionError`, `UnresolvedValueError`), legacy (392-case) and 2026 (294-case) requirements maps, equatorial GEO and inclined geosynchronous Laplace-plane (GLP) eclipse/storage readings, and the 16-entry baseline technology register.
- **Frozen Baseline Evidence (`results/public_evidence/`):** 22 deterministically regenerated CSV/JSON/SVG/Markdown outputs plus `results/source_blocker_matrix.csv` and `results/eclipse/capacity_factor_closure.json` (unchanged since `v1.2.0`).
- **Exploratory Comparator, Diffraction & Storage Audit (`scripts/run_comparator_and_rf_audit.py`):** pure standard-library script generating `results/comparators/comparator_and_rf_coupling_audit.json` (Frazer-Nash 2022 Table 3-1, NASA OTPS 2024 RD1/RD2, TAS ESA 2023, Goubau `2.45`/`5.8 GHz` diffraction coupling, uniform-disc penumbral occultation, finite round-trip storage efficiency `0.75–1.00`, EOL degradation sensitivity, and reader-reuse worked examples).
- **Verification & Provenance:** zero-dependency verification runner (`verify_all_claims.py`), `pytest` suite (`tests/test_standalone_sbsp.py`), primary-source metadata manifest (`data/sources/primary/MANIFEST.yaml`; zero third-party PDFs redistributed), hash-bound bibliography verification receipt (`evidence/BIBLIOGRAPHY_VERIFICATION.json`), obligations ledger (`evidence/OBLIGATIONS.json`), and cryptographic file manifest (`MANIFEST.sha256`).

## Quick Start (Offline Clean Install & Verification)
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.portable.txt
pip install --no-deps -e .
python verify_all_claims.py
pytest -q
python scripts/run_comparator_and_rf_audit.py
```

## How to Apply This Screening Framework to Another Architecture
Researchers can supply their own public aggregate architecture claims using `ArchitectureTarget` and `space_solar_2026_map` (or `legacy_closure_map` when optical concentration and reflector terms are stated):

1. **Minimal worked example (custom transmitter diameter on the 2026 target):**
```python
from sbsp_closure.public_evidence.targets import space_solar_2026_target
from sbsp_closure.public_evidence.closure_map import space_solar_2026_map

target = space_solar_2026_target()
surface = space_solar_2026_map(target, diameters_m=(900.0,))
# 49 rows (7 RF areal masses x 7 unresolved fractions)
# At sigma_RF = 1.0 kg/m^2, f_unres = 0: allowance = 333.98 t (3.93 kW/kg PV DC)
# At sigma_RF = 2.0 kg/m^2, f_unres = 0: allowance = -302.20 t (NaN specific power)
```

2. **Custom external architecture example (NASA OTPS 2024 RD1):**
See `run_reader_reuse_demonstration()` in `scripts/run_comparator_and_rf_audit.py` for a complete worked example constructing an `ArchitectureTarget` directly from Rodgers et al. (2024, Tables 6, 7, 9: `15.69 GW` incident, `5,852 t` dry mass, `2.45 GHz`, `6 km` rectenna) and evaluating it at `D_RF in (1600, 1800) m`. It reproduces NASA's `2.035 GW` peak output (`5.491 GW` PV DC, zero-deduction floor `0.938 kW/kg`) and maps residual PV allowances at NASA's `50%` non-power share (`1,921 t` / `2.86 kW/kg` at `sigma_RF = 0.50 kg/m^2`; `-1,095 t` at `2.00 kg/m^2`).

3. **Inputs, assumptions, unsupported-case behaviour, and decision boundaries:**
- **Required inputs & units:** SI units (`W`, `kg`, `m`, `m^2`, `Hz`, dimensionless efficiencies in `(0, 1]`).
- **Assumptions that must hold:** disjoint additive mass partition, projected-aperture normalisation for `sigma_RF`/`sigma_refl`, and separate electromagnetic verification that `(D_RF, D_rectenna, frequency)` supports the claimed beam-capture efficiency.
- **Unsupported cases (fail closed):** mixing revisions raises `CrossRevisionError`; requiring an `UNRESOLVED` or `CONFLICTING_PUBLIC_VALUES` parameter or assigning a numeric value to an `UNRESOLVED` entry raises `UnresolvedValueError`; non-positive diameters raise `ValueError`; charging HCPV assembly mass over active cell area raises `UnresolvedValueError` via `assert_no_cell_area_mass_term()`.
- **Interface notes:** `space_solar_2026_map()` accepts custom `ArchitectureTarget` objects and `diameters_m`, while retaining a fixed default `mass_target_label` and default RF/unresolved grids.
- **What is required before engineering or investment decisions:** coupled RF/structural/thermal sizing, verified EOL radiation degradation, launch/in-orbit assembly logistics, subsystem qualification testing, and full lifecycle cost modelling.

## Public Primary Sources (Hash-Pinned / DOI-Verified; Not Redistributed)
No third-party PDFs are redistributed in this repository. Every acquired source is pinned by URL/DOI and SHA-256 digest in `data/sources/primary/MANIFEST.yaml`:

| Source | SHA-256 / DOI | Role in Study |
|---|---|---|
| Cash (2019), *Acta Astronautica* 159:170–178 | `d90fcc4b...` / `10.1016/j.actaastro.2019.03.063` | Rounded 2 GW / 2,000 t headline (§1.5), helical `2DH/pi` (§3.1), 4-sun SSSC (§3.3), h-CPV (§§3.5–3.6), inclined GLP `7.7–8.7 deg` & Table 2 variants (`1,070/1,350`, `1,470/1,770`, `2,050 MW_AC/2,010 t`) |
| Baxter et al. (2026), DESNZ RAF036/2425 (OGL v3.0) | `22e21d50...` | 2026 Space Solar `650 MW` / `0.67 kW/kg` column, TAS ESA `0.15 kW/kg` summary, NASA RD1/RD2 summaries (Table 1, p. 12), verification caveats (pp. 11, 13), HARRIER demo (p. 35, fn. 30) |
| Cash (2023), CSAR lecture slides | `3bd1dd8d...` / `10.13140/RG.2.2.21101.67044` | Five-stage legacy chain, AM0 1,365 W/m², 500x, 0.240 kg/m² (sl. 15), 1.7 km & 4-sun (sl. 28), 99.7% factor (sl. 32) |
| Frazer-Nash (2020), BEIS Phase 1 Engineering Report | `2baf31f4...` | 2,000 t / 2 GW / 1.6 km estimate (p. 16), 1 kW/kg (Table 2, p. 19), 70-min equinoctial interruption (pp. 8, 35) |
| Frazer-Nash (2021), BEIS Executive Summary | `c5941e53...` | 2 GW grid delivery (p. 14), 2,000 t, 1.7 km transmitter, 6.7 × 13 km rectenna ellipse (p. 15) |
| Frazer-Nash (2022), ESA Cost-Benefit Final Report | `745f62e8...` | Six-subsystem mass breakdown for 2-sun planar-mirror CASSIOPeiA (`1.44 GW`, `2,064.2 t`, Table 3-1, pp. 20–21 & 45) and `95–98.5%` load factors (§3.2.2.5, p. 22) |
| Rodgers et al. (2024), NASA OTPS Report ID 20230018600 | `60ecde46...` | External comparator: RD1 (`5,852 t`, `2,029 MW` avg at `0.997` CF, `50%` non-power) & RD2 (`10,000 t`, `2,022 MW` avg at `0.60` CF) |
| Mardani et al. (2026), *IEEE JWPT* | `10.1109/JWPT.2026.3654513` | Indoor subscale CASSIE 112-element cross-helix lab demonstrator (`672 W` RF over `6.5 m`) |
| Rodenbeck et al. (2021), *IEEE J. Microwaves* | `10.1109/JMW.2020.3033992` | Peer-reviewed in-space NRL PRAM-FX tile demonstration on X-37B |
| Ayling et al. (2024), *Acta Astronautica* | `10.1016/j.actaastro.2024.08.006` | Peer-reviewed in-space Caltech SSPD-1/MAPLE flexible coherent beaming demonstration in LEO |
| Che, Liu & He (2025), *Joule* | `10.1016/j.joule.2025.102074` | European grid integration of NASA RD1/RD2 profiles (`SBSP-PyPSA-Eur`) |
| Patents GB 2563574 A, EP 3635817 B1, CN 110998976 B | `7c6b3bb9...` / `807b657f...` / `e5ed1c79...` | Bounded GB visual read (pp. 1–22, Claims 1–51); EP granted 1 June 2022 & CN granted 11 March 2022 (no negative asserted on EP/CN) |

## Scientific Boundaries
- All results are **conditional subsystem requirements** inverted from published aggregate claims under declared accounting boundaries — never spacecraft mass predictions or feasibility verdicts.
- `sigma_RF` and `sigma_refl` are **effective projected-area-normalised subsystem masses**, not intrinsic film/helicoid densities (`1.8–2.1x` tighter after geometry conversion).
- Zero-unresolved-mass rows (`M_unresolved = 0`) are **optimistic algebraic ceilings**, not engineering allowances.
- Laboratory demos (CASSIE, HARRIER) and centimetre-to-decimetre in-space demos (PRAM-FX, MAPLE) are tracked separately from gigawatt-scale operational mass closure; full ESA Nebula SOLARIS PDFs remain unretrieved in this environment.

## Licence
- Original code, verification scripts, and documentation: Apache License 2.0 (`LICENSE`, `NOTICE`).
