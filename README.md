# waynestark-sbsp-public-evidence-requirements

Standalone open-source reproducibility repository for:

> **Public-Evidence Requirements Maps for Two Microwave Space-Based Solar Power Architectures: An Under-Determined Power Chain, a Derived Capture-Area Bound and Conditional Subsystem Ceilings**  
> Onur A. W. Aydogan — Waynestark Enterprises Limited  
> Release: `v1.2.0` (archival Zenodo DOI assigned upon public release via GitHub–Zenodo integration; see `CITATION.cff`)

## Scope
This repository contains everything required to inspect, compile, and independently verify the manuscript and its numerical outputs:
- Compiled manuscript PDF and LaTeX source (`paper/SBSP_Public_Evidence_Requirements_Maps.pdf`, `paper/main.tex`, `paper/main.bbl`, `paper/figures/legacy_allowance.pdf`).
- Apache-2.0 Python package (`src/sbsp_closure/public_evidence/`) implementing revision-isolated targets, legacy (392-case) and 2026 (294-case) requirements maps, equatorial and inclined geosynchronous Laplace-plane (GLP) eclipse availability readings with annual energy-conservation uplifts and below-ceiling range handling, and the 16-entry technology evidence register (including `SUBSCALE_EXPERIMENTALLY_DEMONSTRATED`).
- Frozen tabular and JSON outputs (`results/public_evidence/`, `results/source_blocker_matrix.csv`, and scoped equatorial geometry `results/eclipse/capacity_factor_closure.json` with superseded exploratory mass scenarios omitted).
- Primary-source metadata manifest (`data/sources/primary/MANIFEST.yaml`; URLs and SHA-256 digests only, zero third-party PDFs).
- Zero-dependency standard-library independent verification script (`verify_all_claims.py`, including byte-identical regeneration verification of all 22 derived outputs in `results/public_evidence/`), `pytest` regression suite (`tests/test_standalone_sbsp.py`, zero skipped tests), cryptographic manifest (`MANIFEST.sha256`), and non-Git clean-install receipt (`CLEAN_INSTALL_RECEIPT.json`).

## Quick Start (Offline Clean Install & Verification)
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.portable.txt
pip install --no-deps -e .
python verify_all_claims.py
pytest -q
```

## Public Primary Sources (Hash-Pinned / DOI-Verified; Not Redistributed)
No third-party or copyright-restricted PDFs (including Cash 2019 Elsevier *Acta Astronautica*) are redistributed in this repository. Every acquired source is pinned by URL/DOI and exact SHA-256 digest in `data/sources/primary/MANIFEST.yaml` so readers can fetch and audit identical copies independently:

| Source | SHA-256 / DOI | Role in Study |
|---|---|---|
| Cash (2019), *Acta Astronautica* 159:170–178 (Elsevier, not redistributed) | `d90fcc4b7ac3135cededfa12bf3200a2cb00d8c3923cafb83f9cf455ccef7891` | Rounded 2 GW / 2,000 t headline (§1.5), projected helical aperture `2DH/pi` (§3.1), 4-sun SSSC flat-film reflectors (§3.3), h-CPV (§§3.5–3.6), inclined GLP `7.7–8.7 deg` & Table 2 variants (`1,070/1,350`, `1,470/1,770`, `2,050 MW_AC/2,010 t`) |
| Baxter et al. (2026), DESNZ RAF036/2425 (OGL v3.0) | `22e21d5075ae5c8c9f208d9c3262fb65baf54c0cbbcd0cbac186dd6083075908` | 2026 Space Solar large-scale GEO 650 MW column (Table 1, p. 12), verification caveats (pp. 11, 13), and HARRIER 2024 360° WPT demo (p. 35, fn. 30) |
| Cash (2023), CSAR lecture slides (DOI `10.13140/RG.2.2.21101.67044`) | `3bd1dd8d39c56527bc653badec28f7b54efeb9fcf9bfabdd10f035e66e856873` | Tier-4 legacy five-stage chain, AM0 1,365 W/m², 500x, 0.240 kg/m² (slide 15), 1.7 km & 4-sun (slide 28), 99.7% factor (slide 32) |
| Frazer-Nash (2020), BEIS Phase 1 Engineering Report | `2baf31f4dc210a0b7f90907238834b0206726fec1ac26f979062e24db0ebc410` | 2,000 t / 2 GW / 1.6 km estimate citing Cash (2019) (p. 16), 1 kW/kg (Table 2, p. 19), 70-min equinoctial interruption (pp. 8, 35) |
| Frazer-Nash (2021), BEIS Executive Summary | `c5941e53328ddbaa849cdef078c8f9511edcb43232854f8babddd7d020c4a88e` | 2 GW grid delivery (p. 14), 2,000 t, 1.7 km transmitter, 6.7 x 13 km rectenna ellipse (p. 15) |
| Frazer-Nash (2022), ESA Cost-Benefit Final Report | `745f62e8b1aa4827138ea8464eb17cc3dd11fd9a00fef9ecba2aff8256f3c3a1` | Six-document corpus context (no audited aggregate parameter) |
| Mardani et al. (2026), *IEEE J. Wireless Power Technologies* | DOI `10.1109/JWPT.2026.3654513` (QUB Pure record) | Subscale CASSIE 112-element cross-helix retrodirective lab demonstrator (672 W RF across 6.5 m, 172 W/m² peak) |
| Patent GB 2563574 A (Cash, 2018) | `7c6b3bb938269aee5f6d980a0807c370554a3bf439db1b5bd5b95c0aa3390978` | Bounded visual read of description pp. 1–22 and Claims 1–51 |
| Patents EP 3635817 B1 & CN 110998976 B | `807b657f...` / `e5ed1c79...` | Hash-pinned family members; no negative finding asserted |

## Scientific Boundaries
- All results are **conditional subsystem requirements** inverted from published aggregate claims under explicitly declared accounting boundaries — never spacecraft mass predictions or feasibility verdicts in either direction.
- The areal-mass parameters `sigma_RF` and `sigma_refl` are **effective projected-area-normalised subsystem masses**, not intrinsic manufactured surface areal densities; the 2026 diameter scan holds link efficiencies fixed as a **conditional accounting constraint**, not an electromagnetically self-consistent design surface.
- Zero-unresolved-mass rows (`M_unresolved = 0`) represent **optimistic algebraic ceilings**, not engineering allowances or law-derived proofs of physical unattainability.
- Single-maximum-umbral-pass discharge bounds (`2.248` and `0.731 GWh`) apply strictly to uninterrupted delivery throughout a single maximum pass (`67.4464 min`) and are not universal installed-capacity lower bounds for reading A2 when permitted outages are distributed across eclipses; reading A3's `+0.889%` lossless uplift assumes continuous rated delivery during illuminated hours without diverting non-eclipse outages to charging.
- Subscale laboratory demonstrations (CASSIE 112-element cross-helix array and HARRIER 2024) are tracked distinctly from gigawatt-scale operational mass closure.

## Licence
- Original code, verification scripts, and documentation: Apache License 2.0 (`LICENSE`, `NOTICE`).
