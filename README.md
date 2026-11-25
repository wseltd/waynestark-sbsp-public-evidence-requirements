# sbsp-public-evidence-requirements

Standalone open-source reproducibility repository for:

> **Public-Evidence Requirements Maps for Two Microwave Space-Based Solar Power Architectures: An Under-Determined Power Chain, a Derived Capture-Area Bound and Conditional Subsystem Ceilings**  
> Onur A. W. Aydogan — Waynestark Enterprises Limited  
> Release: `v1.0.0` (archival Zenodo DOI assigned upon public release via GitHub–Zenodo integration; see `CITATION.cff`)

## Scope
This repository contains everything required to inspect, compile, and independently verify the manuscript and its numerical outputs:
- Compiled manuscript PDF and LaTeX source (`paper/SBSP_Public_Evidence_Requirements_Maps.pdf`, `paper/main.tex`, `paper/main.bbl`, `paper/figures/legacy_allowance.pdf`).
- Apache-2.0 Python package (`src/sbsp_closure/public_evidence/`) implementing revision-isolated targets, legacy (392-case) and 2026 (294-case) requirements maps, equatorial geostationary eclipse availability readings, and the 14-entry technology evidence register.
- Frozen tabular and JSON outputs (`results/public_evidence/`, `results/eclipse/capacity_factor_closure.json`).
- Zero-dependency standard-library independent verification script (`verify_all_claims.py`), `pytest` regression suite (`tests/test_standalone_sbsp.py`), cryptographic manifest (`MANIFEST.sha256`), and non-Git clean-install receipt (`CLEAN_INSTALL_RECEIPT.json`).

## Quick Start (Offline Clean Install & Verification)
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.portable.txt
pip install --no-deps -e .
python verify_all_claims.py
pytest -q
```

## Public Primary Sources (Hash-Pinned; Not Redistributed)
No third-party or paywalled PDFs are redistributed in this repository. Every acquired public report, presentation, and patent specification is pinned by URL and SHA-256 digest so readers can fetch and check identical bytes independently:

| Source | SHA-256 | Role in Study |
|---|---|---|
| Baxter et al. (2026), DESNZ RAF036/2425 (OGL v3.0) | `22e21d5075ae5c8c9f208d9c3262fb65baf54c0cbbcd0cbac186dd6083075908` | 2026 Space Solar large-scale 650 MW column (Table 1, p. 12) and verification caveats (pp. 11, 13) |
| Cash (2023), CSAR lecture slides (DOI 10.13140/RG.2.2.21101.67044) | `3bd1dd8d39c56527bc653badec28f7b54efeb9fcf9bfabdd10f035e66e856873` | Tier-4 legacy five-stage chain, AM0 1,365 W/m², 500x, 0.240 kg/m² (slide 15), 1.7 km & 4-sun (slide 28), 99.7% factor (slide 32) |
| Frazer-Nash (2020), BEIS Phase 1 Engineering Report | `2baf31f4dc210a0b7f90907238834b0206726fec1ac26f979062e24db0ebc410` | 2,000 t / 2 GW / 1.6 km estimate citing Cash (2019) (p. 16), 1 kW/kg (Table 2, p. 19), 70-min equinoctial interruption (pp. 8, 35) |
| Frazer-Nash (2021), BEIS Executive Summary | `c5941e53328ddbaa849cdef078c8f9511edcb43232854f8babddd7d020c4a88e` | 2 GW grid delivery (p. 14), 2,000 t, 1.7 km transmitter, 6.7 x 13 km rectenna ellipse (p. 15) |
| Frazer-Nash (2022), ESA Cost-Benefit Final Report | `745f62e8b1aa4827138ea8464eb17cc3dd11fd9a00fef9ecba2aff8256f3c3a1` | Five-document corpus context (no audited aggregate parameter) |
| Patent GB 2563574 A (Cash, 2018) | `7c6b3bb938269aee5f6d980a0807c370554a3bf439db1b5bd5b95c0aa3390978` | Bounded visual read of description pp. 1–22 and Claims 1–51 |
| Patents EP 3635817 B1 & CN 110998976 B | `807b657f...` / `e5ed1c79...` | Hash-pinned family members; no negative finding asserted |

## Scientific Boundaries
- All results are **conditional subsystem requirements** inverted from published aggregate claims under explicitly declared accounting boundaries — never spacecraft mass predictions or feasibility verdicts in either direction.
- Zero-unresolved-mass rows (`M_unresolved = 0`) represent **optimistic algebraic ceilings**, not engineering allowances or law-derived proofs of physical unattainability.
- Negative statements about architecture parameters are scoped strictly to the examined passages and records of the four-document architecture survey for the two large-scale revisions (with the technology register additionally drawing on pinned patent holdings, GB-only negative).

## Licence
- Original code, verification scripts, and documentation: Apache License 2.0 (`LICENSE`, `NOTICE`).
