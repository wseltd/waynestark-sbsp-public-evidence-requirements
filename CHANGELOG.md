# Changelog

All notable changes to `waynestark-sbsp-public-evidence-requirements` are documented here.

## v1.5.0 (2026-12-18)
Substantive publication-readiness revision reframing the work as a **Technical Note and Reproducible Evidence Synthesis** while preserving all 22 frozen baseline artifacts in `results/public_evidence/` and `results/eclipse/capacity_factor_closure.json` byte-for-byte unchanged.

### Substantive corrections and additions
- **Primary-source correction (`Frazer-Nash 2022`):** Corrected the erroneous "programme context only" description of `fn2022costbenefit` (ESA Cost-Benefit Analysis Report, SHA-256 `745f62e8...`). Documented its six-subsystem mass breakdown for a distinct 2-sun planar-mirror CASSIOPeiA variant (`1.44 GW`, `2,064.2 t`, `0.698 kW/kg`, Table 3-1, pp. 20–21 & 45: `9.6%` listed non-PV/RF/reflector mass without propellant, thermal, shielding, or margin lines) and its `95–98.5%` eclipse-adjusted load factors (Section 3.2.2.5, p. 22). Added `fn2022costbenefit` to `data/sources/primary/MANIFEST.yaml`.
- **Reconciled external comparators:** Added Table 2 comparing both audited revisions against Frazer-Nash (2022) Table 3-1, NASA OTPS (2024) Report ID 20230018600 (`RD1` `0.348 kW/kg` peak / `0.347` avg at `50%` non-power mass and `0.997` GEO CF; `RD2` `0.337` peak / `0.202` avg), and Thales Alenia Space ESA SOLARIS (2023) summary (`0.15 kW/kg`, transcribed in DESNZ 2026 Table 1; full ESA Nebula PDFs explicitly marked unretrieved).
- **Exploratory RF diffraction coupling check (`scripts/run_comparator_and_rf_audit.py`):** Added pure-stdlib Goubau/Fraunhofer analysis showing that `1,600–1,700 m` is diffraction-matched at `2.45 GHz` for the UK `6.7 x 13 km` ellipse (`tau = 1.79–1.90`, `83.8%` Airy), whereas at `5.8 GHz` for a `6.7 km` circle `500 m` is diffraction-inconsistent with `0.77` reception at UK latitude (`tau = 0.95`, `eta_beam <= 59.4%`), diffraction-matched apertures sit near `580–1,000 m`, and `1,700 m` (`0.17–0.43 kg/m^2`) is the oversized `2.45 GHz`-class scan edge.
- **Energy, penumbra & storage accounting:** Disclosed the `8,760` vs `8,765.81` vs `8,766 h` year-length convention (`0.066%`, `0.051 h/yr`); evaluated uniform-solar-disc penumbral occultation (`82.21 h/yr` in `8,760 h`, `+6.6%` above umbra); quantified finite round-trip storage efficiency (`eta_rt = 0.75–1.00`, raising A2 uplift to `+0.65%–+0.81%` at `80–90%` efficiency with penumbra); and documented helicoid (`2.08x`) and dual-mirror SSSC (`>= 1.77x`) physical-to-projected area ratios plus `15–20%` EOL degradation sensitivity.
- **In-space demonstrations & bibliography verification:** Added peer-reviewed in-space demonstrations (`Rodenbeck et al. 2021` PRAM-FX; `Ayling et al. 2024` Caltech SSPD-1/MAPLE) and European grid integration context (`Che, Liu & He 2025` *Joule*). Verified all 14 bibliography entries (6 DOI entries live via Crossref/DataCite; 8 non-DOI primary reports/patents substantiated via hash-pinned authority records) and added hash-bound `evidence/BIBLIOGRAPHY_VERIFICATION.json`, checked by `verify_all_claims.py` and `tests/test_standalone_sbsp.py`.
- **Metadata, framing & hygiene fixes:** Streamlined the Abstract, added reader-reuse worked examples (including NASA RD1) to `README.md`, fixed `EP3635817B1` grant date (`2022-06-01`) and `redistribution_decision: not_redistributed` in `MANIFEST.yaml`, synchronised `paper/main.bbl`, removed internal control-system identifiers from `evidence/OBLIGATIONS.json`, and aligned version metadata across `README.md`, `CITATION.cff`, `pyproject.toml`, `paper/metadata.yaml`, and `verify_all_claims.py`.

### Preserved numerical record
- Zero changes to `src/sbsp_closure/public_evidence/` core calculation modules, zero changes to any of the 22 frozen files in `results/public_evidence/`, and zero changes to `results/eclipse/capacity_factor_closure.json` or `results/source_blocker_matrix.csv`.

## v1.4.0 (2026-12-01)
- Reformatted main manuscript to compact two-column article and moved complete 48-entry parameter ledger, 16-entry technology register, and primary-source passage locators into companion `paper/SBSP_Supplementary_Material.pdf`.

## v1.3.0 (2026-11-29)
- Streamlined prose and removed repetitive lists while preserving all calculations and tables.

## v1.2.0 (2026-11-25)
- Added Cash (2019) Table 2 GLP variants, inclined GLP eclipse integrals, annual energy-conservation uplifts, shadow-boundary comparison, and 2-way tied-maximum verification.

## v1.1.0 (2026-11-25)
- Added scoped standalone eclipse JSON and byte-identical artefact regeneration check.

## v1.0.0 (2026-11-25)
- Initial standalone release of public-evidence requirements maps and verification suite.
