"""Resolution of the project's data, configuration and output locations.

Centralised so that no module hard-codes a relative path and no command has to
be run from a particular directory to work.  The root is discovered by walking
upwards for ``pyproject.toml``, which makes the CLI usable from anywhere inside
a checkout and from an editable install, while ``ProjectPaths.at`` lets a test
point the whole pipeline at a temporary tree.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

__all__ = ["ProjectPaths", "find_repository_root"]


def find_repository_root(start: Path | None = None) -> Path:
    """Return the nearest ancestor of ``start`` containing ``pyproject.toml``.

    Falls back to the current working directory when no marker is found, rather
    than raising: an installed wheel run outside a checkout should still be able
    to accept explicit paths on the command line.
    """
    origin = (start if start is not None else Path(__file__)).resolve()
    for candidate in (origin, *origin.parents):
        if (candidate / "pyproject.toml").is_file():
            return candidate
    return Path.cwd()


@dataclass(frozen=True, slots=True)
class ProjectPaths:
    """Every path the pipeline reads or writes, resolved from one root."""

    root: Path
    claims: Path
    boundaries: Path
    paper_manifest: Path
    acceptance_criteria: Path
    architecture_base: Path
    architecture_dir: Path
    results_dir: Path
    evidence_dir: Path

    @classmethod
    def at(cls, root: Path) -> ProjectPaths:
        """Build the default layout beneath ``root``."""
        return cls(
            root=root,
            claims=root / "data" / "claims" / "architecture_claims.yaml",
            boundaries=root / "config" / "system_boundaries.yaml",
            paper_manifest=root / "data" / "sources" / "paper_manifest.yaml",
            acceptance_criteria=root / "config" / "reproduction_acceptance.yaml",
            architecture_base=root / "config" / "architectures" / "_base.yaml",
            architecture_dir=root / "config" / "architectures",
            results_dir=root / "results",
            evidence_dir=root / "evidence",
        )

    def architecture(self, key: str) -> Path:
        """Return the configuration file for architecture ``key``."""
        return self.architecture_dir / f"{key}.yaml"

    @classmethod
    def discover(cls) -> ProjectPaths:
        """Build the default layout beneath the discovered repository root."""
        return cls.at(find_repository_root())

    @property
    def claim_csv(self) -> Path:
        """Machine-readable normalised ledger."""
        return self.results_dir / "claim_normalisation.csv"

    @property
    def claim_report(self) -> Path:
        """Human-readable evidence report."""
        return self.evidence_dir / "CLAIM_NORMALISATION_REPORT.md"

    @property
    def run_manifest(self) -> Path:
        """Deterministic record of the run that produced the artefacts above."""
        return self.evidence_dir / "run_manifest.json"

    @property
    def sps_alpha_result(self) -> Path:
        """Machine-readable SPS-ALPHA reproduction result."""
        return self.results_dir / "sps_alpha_drm5_reproduction.json"

    @property
    def sps_alpha_mass_ledger(self) -> Path:
        """SPS-ALPHA reconstructed mass ledger, one row per subsystem."""
        return self.results_dir / "sps_alpha_drm5_mass_ledger.csv"

    @property
    def sps_alpha_power_ledger(self) -> Path:
        """SPS-ALPHA power ledger, one row per node in the chain."""
        return self.results_dir / "sps_alpha_drm5_power_ledger.csv"

    @property
    def sps_alpha_report(self) -> Path:
        """Human-readable SPS-ALPHA reproduction evidence report."""
        return self.evidence_dir / "SPS_ALPHA_REPRODUCTION.md"

    @property
    def identifiability_result(self) -> Path:
        """Machine-readable structural identifiability analysis."""
        return self.results_dir / "identifiability_analysis.json"

    @property
    def identifiability_report(self) -> Path:
        """Human-readable structural identifiability evidence report."""
        return self.evidence_dir / "IDENTIFIABILITY_ANALYSIS.md"

    @property
    def reduced_acceptance_criteria(self) -> Path:
        """Pre-registered gates for the architecture-specific reduced model."""
        return self.root / "config" / "reduced_model_acceptance.yaml"

    @property
    def reduced_results_dir(self) -> Path:
        """Result namespace of the reduced model.

        Separate from ``results/`` so that the STATE B artefacts preserved at
        tag ``sbsp-state-b-unidentifiable-20260817`` are never overwritten by a
        later model.  A superseded failure that has been edited is no longer
        evidence of anything.
        """
        return self.results_dir / "reduced"

    @property
    def reduced_calibration_result(self) -> Path:
        """Machine-readable reduced-model calibration result."""
        return self.reduced_results_dir / "sps_alpha_drm5_reduced_calibration.json"

    @property
    def reduced_identifiability_result(self) -> Path:
        """Machine-readable identifiability analysis of the reduced model."""
        return self.reduced_results_dir / "sps_alpha_drm5_reduced_identifiability.json"

    @property
    def reduced_admissible_domain_result(self) -> Path:
        """Machine-readable admissible-domain and mass-bound analysis."""
        return self.reduced_results_dir / "sps_alpha_drm5_admissible_domain.json"

    @property
    def reduced_mass_ledger(self) -> Path:
        """Reduced-model mass ledger, one row per Table 7-7 module type."""
        return self.reduced_results_dir / "sps_alpha_drm5_reduced_mass_ledger.csv"

    @property
    def reduced_report(self) -> Path:
        """Human-readable reduced-model calibration evidence report."""
        return self.evidence_dir / "REDUCED_MODEL_CALIBRATION.md"

    @property
    def normalisation_table(self) -> Path:
        """Cross-architecture normalisation table under one boundary version."""
        return self.results_dir / "architecture_normalisation.csv"

    @property
    def closure_bounds(self) -> Path:
        """First closure bounds for every architecture and every swept life."""
        return self.results_dir / "closure_bounds.csv"

    @property
    def assumption_ledger(self) -> Path:
        """Every assumption behind every architecture result, with its provenance."""
        return self.results_dir / "assumption_ledger.csv"

    @property
    def provenance_ledger(self) -> Path:
        """Every reported figure a result is compared against, with its locator."""
        return self.results_dir / "provenance_ledger.csv"

    @property
    def declared_gaps(self) -> Path:
        """Every real term the model omits, with the direction of its bias."""
        return self.results_dir / "declared_gaps.csv"

    @property
    def closure_report(self) -> Path:
        """Human-readable technical report for the architecture audit."""
        return self.evidence_dir / "CLOSURE_AUDIT_REPORT.md"

    @property
    def envelope_dir(self) -> Path:
        """Results of the Class 1 physics envelope, kept in their own directory.

        Separate from ``results/`` proper because these artefacts answer a
        different question from the architecture audit: the audit evaluates one
        declared point, the envelope bounds a whole declared box.  Mixing them in
        one directory would invite a reader to compare a bound with a point.
        """
        return self.results_dir / "envelope"

    @property
    def envelope_subsystem_minima(self) -> Path:
        """Every subsystem's physics floor and declared floor, one row each."""
        return self.envelope_dir / "class1_subsystem_minima.csv"

    @property
    def envelope_summary(self) -> Path:
        """The whole Class 1 evaluation, machine-readable."""
        return self.envelope_dir / "class1_envelope.json"

    @property
    def envelope_parameters(self) -> Path:
        """Every parameter, its declared interval, and the endpoint the envelope took."""
        return self.envelope_dir / "favourable_parameter_envelope.csv"

    @property
    def envelope_feasibility_map(self) -> Path:
        """One row per swept point of every feasibility axis."""
        return self.envelope_dir / "mass_budget_feasibility_map.csv"

    @property
    def envelope_closure_frontier(self) -> Path:
        """The two-parameter grid over the dominant areal masses."""
        return self.envelope_dir / "mass_budget_closure_frontier.csv"

    @property
    def envelope_material_targets(self) -> Path:
        """The material-property target vector later materials work consumes."""
        return self.envelope_dir / "material_property_targets.csv"

    @property
    def envelope_unbounded(self) -> Path:
        """Every unbounded quantity, with the reason it is unbounded."""
        return self.envelope_dir / "unbounded_quantities.csv"

    @property
    def envelope_report(self) -> Path:
        """The Class 1 physics envelope evidence report."""
        return self.evidence_dir / "CASSIOPEIA_PHYSICS_ENVELOPE.md"

    @property
    def feasibility_report(self) -> Path:
        """The mass-budget feasibility map evidence report."""
        return self.evidence_dir / "MASS_BUDGET_FEASIBILITY_MAP.md"

    @property
    def class1_v2_dir(self) -> Path:
        """Result namespace of the corrected Class 1 corner.

        Separate from ``results/envelope/`` so that the Class 1 artefacts
        preserved at tag ``sbsp-class1-pass-checkpoint-20260817`` are never
        overwritten by the audit that corrects them.  The checkpoint is the
        evidence that the corner once read 1,719 tonnes; editing it would
        destroy the only record of what was corrected.
        """
        return self.results_dir / "class1_v2"

    @property
    def class1_zero_mass_items(self) -> Path:
        """Every audited subsystem, its disposition and its lower bound.

        At the top of ``results/`` rather than inside the version directory
        because it is the artefact the completeness brief names by path, and a
        named deliverable that moved would not be found.
        """
        return self.results_dir / "cassiopeia_class1_zero_mass_items.csv"

    @property
    def class1_completeness_summary(self) -> Path:
        """The whole completeness audit, machine-readable."""
        return self.class1_v2_dir / "class1_completeness_audit.json"

    @property
    def class1_grid_specification(self) -> Path:
        """The closure grid's full specification and what its passing fraction is not."""
        return self.class1_v2_dir / "class1_grid_specification.json"

    @property
    def class1_passing_region(self) -> Path:
        """One row per satisfying grid cell, with its analytic headroom."""
        return self.class1_v2_dir / "class1_passing_region.csv"

    @property
    def class1_perturbation_radii(self) -> Path:
        """Per-parameter and joint perturbation radii of the passing region."""
        return self.class1_v2_dir / "class1_perturbation_radii.csv"

    @property
    def class1_completeness_report(self) -> Path:
        """The Class 1 mass-ledger completeness audit evidence report."""
        return self.evidence_dir / "CASSIOPEIA_CLASS1_COMPLETENESS_AUDIT.md"

    @property
    def class1_grid_label_report(self) -> Path:
        """The grid-label correction and passing-region robustness evidence report."""
        return self.evidence_dir / "CASSIOPEIA_CLASS1_GRID_LABEL_AND_ROBUSTNESS.md"

    @property
    def eclipse_dir(self) -> Path:
        """Results of the capacity-factor and eclipse closure, in their own namespace.

        Separate from ``results/envelope/`` because that directory is preserved
        at tag ``sbsp-class1-pass-checkpoint-20260817`` and answers a different
        question: the envelope bounds one platform's mass, while this analysis
        asks what operating concept the platform is part of.  A superseded
        checkpoint that has been overwritten is no longer evidence of anything.
        """
        return self.results_dir / "eclipse"

    @property
    def capacity_factor_scenarios(self) -> Path:
        """Every capacity-factor scenario and variant, one row each.

        Written at the top of ``results/`` rather than inside
        :attr:`eclipse_dir` because it is the artefact a reader is sent to: the
        five scenarios side by side are the deliverable, and the supporting
        tables beneath them are not.
        """
        return self.results_dir / "capacity_factor_scenarios.csv"

    @property
    def eclipse_storage_requirement(self) -> Path:
        """The storage duty, the declared derating band and the thermodynamic ceilings."""
        return self.eclipse_dir / "storage_requirement.csv"

    @property
    def eclipse_summary(self) -> Path:
        """The whole capacity-factor closure analysis, machine-readable."""
        return self.eclipse_dir / "capacity_factor_closure.json"

    @property
    def eclipse_report(self) -> Path:
        """The capacity-factor and eclipse closure evidence report."""
        return self.evidence_dir / "CAPACITY_FACTOR_ECLIPSE_CLOSURE.md"

    @property
    def class2_dir(self) -> Path:
        """Result namespace of the Class 2 measured-assembly ledger.

        Its own directory because Class 2 answers a different question from
        every artefact above it: those bound a declared parameter box, this one
        builds assemblies of materials that exist. Mixing them would invite a
        reader to compare a bound with a construction, and would also risk
        overwriting the Class 1 artefacts preserved at tag
        ``sbsp-class1-corrected-20260817``, which is what makes the corrected
        corner checkable at all.
        """
        return self.results_dir / "class2"

    @property
    def class2_material_records(self) -> Path:
        """Every measured material property, with its state, source and uncertainty."""
        return self.class2_dir / "material_records.csv"

    @property
    def class2_assembly_constituents(self) -> Path:
        """Every layer and counted part of every candidate assembly, one row each."""
        return self.class2_dir / "assembly_constituents.csv"

    @property
    def class2_blanket_alternatives(self) -> Path:
        """The coupled photovoltaic alternatives, one row per alternative."""
        return self.class2_dir / "pv_coupled_alternatives.csv"

    @property
    def class2_panel_candidates(self) -> Path:
        """The complete RF panel candidates against the areal-mass ceiling."""
        return self.class2_dir / "rf_panel_candidates.csv"

    @property
    def class2_distribution_topologies(self) -> Path:
        """The five distribution topologies, every mass term kept separate."""
        return self.class2_dir / "distribution_topologies.csv"

    @property
    def class2_aperture_pairs(self) -> Path:
        """Candidate transmitter and rectenna pairs against six separate constraints."""
        return self.class2_dir / "aperture_pairs.csv"

    @property
    def class2_mass_bases(self) -> Path:
        """Every mass entry on its own basis, never summed across bases."""
        return self.class2_dir / "lifetime_mass_bases.csv"

    @property
    def class2_missing_data(self) -> Path:
        """Everything the ledger needs and does not have, with the bias of each gap."""
        return self.class2_dir / "missing_data.csv"

    @property
    def class2_summary(self) -> Path:
        """The whole Class 2 ledger, machine-readable."""
        return self.class2_dir / "class2_assembly_ledger.json"

    @property
    def class2_report(self) -> Path:
        """The Class 2 measured-assembly ledger evidence report."""
        return self.evidence_dir / "CLASS2_MEASURED_ASSEMBLY_LEDGER.md"

    def run_manifest_for(self, run_id: str) -> Path:
        """Return the manifest path for a named run.

        Runs are named rather than timestamped so that re-running a command
        overwrites its own manifest and a diff between two commits shows what
        changed in the analysis rather than what changed in the clock.
        """
        return self.evidence_dir / f"run_manifest_{run_id}.json"
