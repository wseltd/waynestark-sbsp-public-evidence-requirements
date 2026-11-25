"""Technology-evidence classification for every HCPV and RF input.

The two errors this module exists to prevent
----------------------------------------------
**Claiming present closure from a modelled concept.**  A projection with an
impeccable citation is still a projection.  :func:`assert_no_future_modelled_in`
refuses any closure claim that draws on a ``FUTURE_MODELLED`` entry.

**Imposing ordinary flown-array performance on CASSIOPeiA.**  A conventional
one-sun blanket at 0.15 kg/m^2 is qualified hardware, and it is *not* evidence
about a 500x concentrating assembly with a conical film reflector and microscale
optics.  Using it as one is what produced the withdrawn result, in the
pessimistic direction; using its *specific power* would repeat the error in the
optimistic direction.  Entries carrying
:attr:`TechnologyEntry.forbidden_as_cassiopeia_analogue` may not be substituted
into either target.

Why the middle class matters
------------------------------
``MEASURED_RESEARCH`` is where the interesting evidence sits: Caltech's
high-concentration photovoltaic and flexible phased-array demonstrations are
real measurements on real articles, at scales and durations far short of a
qualified spacecraft.  They constrain what is plausible without establishing
what is buildable, and flattening them into either neighbouring class would lose
exactly that distinction.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from .provenance import TechnologyClass, VerificationStatus

__all__ = [
    "TECHNOLOGY_REGISTER",
    "TechnologyEntry",
    "assert_no_future_modelled_in",
    "entries_for",
]

_PRESENT = TechnologyClass.PRESENT_QUALIFIED
_RESEARCH = TechnologyClass.MEASURED_RESEARCH
_SUBSCALE = TechnologyClass.SUBSCALE_EXPERIMENTALLY_DEMONSTRATED
_FUTURE = TechnologyClass.FUTURE_MODELLED
_NAMED = TechnologyClass.NAMED_IN_SOURCE
_BACKGROUND = TechnologyClass.UNVERIFIED_BACKGROUND

_BACKED = VerificationStatus.SOURCE_BACKED
_UNCHECKED = VerificationStatus.NOT_VERIFIED_IN_THIS_AUDIT


@dataclass(frozen=True, slots=True)
class TechnologyEntry:
    """One input, with what has actually been built to support it."""

    key: str
    subsystem: str
    technology: TechnologyClass
    what_exists: str
    what_it_does_not_establish: str
    forbidden_as_cassiopeia_analogue: bool = False
    #: What the classification actually rests on, with a locator where one
    #: exists. Added 13 September 2026: two entries were classified from a
    #: component being NAMED on an architecture slide, which is not evidence of
    #: space qualification or of a service-life result. Where the held evidence
    #: does not support the classification, this field states the verification
    #: limit rather than supplying a locator that was never checked.
    classification_basis: str = "VERIFICATION LIMIT: no locator recorded in this audit."
    #: Whether a locator for the assertion is held here. Added 14 September
    #: 2026. It does not soften the class: where the audit held no locator the
    #: CLASS ITSELF was demoted, because a warning printed beneath an
    #: unsupported qualification class does not repair the class.
    verification: VerificationStatus = VerificationStatus.NOT_VERIFIED_IN_THIS_AUDIT

    @property
    def may_support_present_closure(self) -> bool:
        """Whether this entry may enter a claim that closure holds today."""
        return self.technology.may_support_present_closure


#: Every HCPV and RF input the audit touches, classified.
#:
#: Reclassified 14 September 2026.  The register previously carried five
#: PRESENT_QUALIFIED and two MEASURED_RESEARCH entries whose only recorded
#: basis was general engineering knowledge or a component being named on an
#: architecture slide.  Those classes asserted flight qualification and
#: measurement that nothing held here establishes, so the CLASSES were changed
#: rather than annotated.  None of this shows any of the hardware to be
#: unqualified or unmeasured; it shows that this audit did not check.
TECHNOLOGY_REGISTER: tuple[TechnologyEntry, ...] = (
    # ---- photovoltaic conversion
    TechnologyEntry(
        key="azurspace_cp44_triple_junction_cell",
        subsystem="HCPV",
        technology=_NAMED,
        verification=_BACKED,
        what_exists=(
            "The cell NAMED in the checked architecture presentation as the "
            "assumed photovoltaic device."
        ),
        classification_basis=(
            "SRC_CASH_2023_CSAR printed slide 15 (PDF p. 16; historically slide 14) "
            "names the part. That locator supports one fact: which cell the architecture "
            "assumes. No qualification datasheet, test report or in-service performance "
            "record was retrieved by this audit, so qualification is NOT ESTABLISHED BY "
            "THE EVIDENCE EXAMINED HERE. Read that as a limit of this audit, "
            "not as a finding that the product is unqualified."
        ),
        what_it_does_not_establish=(
            "Space qualification, or that the assumed conversion efficiency "
            "holds at the modelled operating point under 500x concentration "
            "for a full service life. The life basis is unresolved."
        ),
    ),
    TechnologyEntry(
        key="conventional_flown_flexible_blanket",
        subsystem="HCPV",
        technology=_BACKGROUND,
        verification=_UNCHECKED,
        what_exists=(
            "Background description only: conventional one-sun flexible arrays "
            "have flown. This audit retrieved no areal mass, no degradation "
            "record and no specific article, and uses no number from any."
        ),
        classification_basis=(
            "No locator recorded in this audit. The entry previously carried "
            "PRESENT_QUALIFIED together with a 0.15-0.5 kg/m^2 areal-mass range "
            "and 'in-service degradation data' under what it establishes; "
            "neither the class nor the range had a retrieved source here, and "
            "both have been withdrawn rather than footnoted."
        ),
        what_it_does_not_establish=(
            "Anything about a concentrating assembly. It has no reflector, no "
            "concentrator optics and no microscale stage. As unverified "
            "background it establishes nothing at all for this audit."
        ),
        forbidden_as_cassiopeia_analogue=True,
    ),
    TechnologyEntry(
        key="caltech_high_concentration_photovoltaic_demonstration",
        subsystem="HCPV",
        technology=_BACKGROUND,
        verification=_UNCHECKED,
        what_exists=(
            "Background description only: high-concentration photovoltaic "
            "articles are reported in the research literature. No specific "
            "report was retrieved or hashed here and no measured figure from "
            "one is used anywhere in this work."
        ),
        classification_basis=(
            "No publication locator recorded in this audit. MEASURED_RESEARCH "
            "asserted that measurements on a real article are held here. They "
            "are not, so the class was withdrawn to unverified background."
        ),
        what_it_does_not_establish=(
            "A qualified CASSIOPeiA assembly at the assumed capture area, and "
            "nor any measured specific power: with no retrieved report this "
            "audit cannot cite one."
        ),
    ),
    TechnologyEntry(
        key="cassiopeia_four_sun_system_concentration",
        subsystem="HCPV",
        technology=_FUTURE,
        verification=_BACKED,
        what_exists="A described architecture with a stated 4-sun system concentration.",
        classification_basis=(
            "SRC_CASH_2023_CSAR slide 28, the locator already carried by the "
            "ledger entry system_concentration_suns. The source states the "
            "figure for a described architecture; nothing here is built."
        ),
        what_it_does_not_establish="Any built article at any scale.",
    ),
    TechnologyEntry(
        key="cassiopeia_microscale_hcpv_125x",
        subsystem="HCPV",
        technology=_FUTURE,
        verification=_BACKED,
        what_exists="A described microscale concentration stage giving 500x in total.",
        classification_basis=(
            "SRC_CASH_2023_CSAR printed slide 15 (PDF p. 16; historically slide 14) "
            "states the 500x total, the locator carried by the ledger entry "
            "total_concentration_ratio; the 125x microscale stage is the ledger's "
            "derived quotient 500/4."
        ),
        what_it_does_not_establish=(
            "A measured optical efficiency, areal mass or thermal behaviour for the combined stage."
        ),
    ),
    TechnologyEntry(
        key="cassiopeia_conical_film_reflector",
        subsystem="HCPV",
        technology=_FUTURE,
        verification=_BACKED,
        what_exists="A described solid-state symmetrical concentrator formed from flat film.",
        classification_basis=(
            "SRC_CASH_2019_ACTA Section 3.3 (pp. 173-175, Fig. 7; retrieved and "
            "hash-pinned) describes the 4-sun Solid-State Symmetrical Concentrator "
            "(SSSC) formed from primary concave-conic and secondary convex-conic flat-"
            "film reflectors, corroborated by SRC_CASH_2023_CSAR slide 28. The class "
            "stays FUTURE_MODELLED: no areal mass, deployed figure accuracy, or "
            "in-space lifetime is established."
        ),
        what_it_does_not_establish="Any areal mass, deployed figure accuracy or lifetime.",
    ),
    TechnologyEntry(
        key="astral_ultrathin_radiation_protection",
        subsystem="HCPV",
        technology=_FUTURE,
        verification=_UNCHECKED,
        what_exists="A concept for ultrathin radiation protection with modelled performance.",
        classification_basis=(
            "No locator recorded in this audit. The class claims no maturity "
            "and no number from this entry enters any calculation."
        ),
        what_it_does_not_establish=(
            "Any measured article. It may not be used to claim present closure, and any "
            "mass budget relying on it is a statement about a possible future."
        ),
    ),
    TechnologyEntry(
        key="whole_satellite_areal_mass_0p240",
        subsystem="HCPV+RF+structure",
        technology=_FUTURE,
        verification=_BACKED,
        what_exists="A published whole-satellite areal mass for an unbuilt spacecraft.",
        classification_basis=(
            "SRC_CASH_2023_CSAR printed slide 15 (PDF p. 16; historically slide 14), "
            "the locator already carried by the ledger entry "
            "whole_satellite_areal_mass_kg_per_m2. The source states the figure; "
            "it is a projection for an unbuilt spacecraft, which is what "
            "FUTURE_MODELLED records."
        ),
        what_it_does_not_establish=(
            "Any subsystem mass. It is a total with no ledger, which is the single "
            "blocking gap of the legacy audit."
        ),
    ),
    # ---- radio frequency
    TechnologyEntry(
        key="solid_state_gan_amplifier_2p45_5p8_ghz",
        subsystem="RF",
        technology=_BACKGROUND,
        verification=_UNCHECKED,
        what_exists=(
            "Background description only: solid-state amplifiers at the "
            "candidate carrier frequencies are ordinary industrial hardware. "
            "No part, datasheet or qualification record was retrieved here."
        ),
        classification_basis=(
            "No locator recorded in this audit. The entry previously read "
            "'Qualified solid-state amplifiers at both candidate carriers' "
            "under PRESENT_QUALIFIED, which asserts a qualification record "
            "this audit does not hold. Withdrawn to unverified background."
        ),
        what_it_does_not_establish=(
            "Behaviour of a 1.7 billion element population over decades, nor the mass of "
            "the panel that carries them, which dominates the aperture term."
        ),
    ),
    TechnologyEntry(
        key="printed_patch_array_panel",
        subsystem="RF",
        technology=_BACKGROUND,
        verification=_UNCHECKED,
        what_exists=(
            "Background description only: printed patch arrays are ordinary "
            "manufactured hardware. No specific article is recorded here."
        ),
        classification_basis=(
            "No locator recorded in this audit. PRESENT_QUALIFIED asserted a "
            "flight-qualification record for a class of hardware; generic "
            "manufacturability is not that record."
        ),
        what_it_does_not_establish=(
            "That an electrically thin, gossamer-areal-mass variant radiates efficiently. "
            "That question needs a full-wave model this audit does not run."
        ),
        forbidden_as_cassiopeia_analogue=True,
    ),
    TechnologyEntry(
        key="caltech_flexible_phased_array_demonstration",
        subsystem="RF",
        technology=_BACKGROUND,
        verification=_UNCHECKED,
        what_exists=(
            "Background description only: small-scale flexible phased-array "
            "power transmission has been reported as flight-demonstrated. This "
            "audit retrieved no mission report and uses no figure from one."
        ),
        classification_basis=(
            "No publication locator recorded in this audit. MEASURED_RESEARCH "
            "asserted held measurements; it has been withdrawn for the same "
            "reason as the photovoltaic demonstration entry."
        ),
        what_it_does_not_establish=(
            "Kilometre-scale phase coherence, nor a panel areal mass at operating "
            "temperature over a full aperture."
        ),
    ),
    TechnologyEntry(
        key="cassiopeia_helical_phased_array",
        subsystem="RF",
        technology=_FUTURE,
        verification=_BACKED,
        what_exists=(
            "A patented architecture with 360 degree beam steering, disclosed in "
            "a retrieved and hash-pinned patent family."
        ),
        classification_basis=(
            "GB2563574A, and its family members EP3635817B1 and CN110998976B, "
            "all retrieved, hash-pinned and repository-tracked in "
            "data/sources/primary/MANIFEST.yaml. CORRECTED 15 September 2026: "
            "this entry previously stated that no patent document was retrieved "
            "here, which was false -- the patents were pinned in this "
            "repository's own source manifest and the claim was made without "
            "checking it. SCOPE BOUNDARY: the bounded visual read of GB2563574A "
            "(description pp. 1-22 and Claims 1-51) found no numerical satellite "
            "mass, total delivered electrical power, specific power, or mass per "
            "unit power; it states a typical 1 to 1.5 km GSO array X,Y,Z dimension "
            "(not an identified circular transmitter diameter) and a 5.8 GHz "
            "embodiment. No negative finding is asserted for EP3635817B1 (15 granted "
            "claims, not read in full) or CN110998976B (historical machine "
            "translation). FUTURE_MODELLED is unchanged: a patent specification "
            "discloses a design, never a built article."
        ),
        what_it_does_not_establish="Any built aperture, areal mass or thermal performance.",
    ),
    TechnologyEntry(
        key="qub_cassie_112_element_cross_helix_array",
        subsystem="RF",
        technology=_SUBSCALE,
        verification=_BACKED,
        what_exists=(
            "Subscale laboratory hardware: a 112-element (7 layers x 16 elements) "
            "2.4 GHz cross-helix retrodirective beaming array demonstrated indoors "
            "under the UKSA/DESNZ-funded CASSIE programme (672 W RF across 6.5 m "
            "to a 144-element rectenna; 172 W/m^2 peak measured power density)."
        ),
        classification_basis=(
            "Mardani et al. (2026), IEEE Journal on Wireless Power Technologies, "
            "DOI 10.1109/JWPT.2026.3654513 (verified via Queen's University Belfast "
            "Pure institutional record and published abstract metadata). Confirms "
            "subscale experimental validation of the cross-helix retrodirective "
            "architecture at laboratory scale."
        ),
        what_it_does_not_establish=(
            "Kilometre-scale phase coherence, space qualification, gossamer areal "
            "mass, thermal equilibrium in orbit, or gigawatt-scale mass closure."
        ),
    ),
    TechnologyEntry(
        key="space_solar_harrier_360_wpt_demonstrator",
        subsystem="RF",
        technology=_SUBSCALE,
        verification=_BACKED,
        what_exists=(
            "Subscale laboratory hardware: the 2024 HARRIER 360-degree solid-state "
            "wireless power transmission demonstrator operating without moving parts."
        ),
        classification_basis=(
            "SRC_DESNZ_2026_RAF036 Section 4.1 (p. 35 and footnote 30; retrieved and "
            "hash-pinned) explicitly records the 2024 successful demonstration of "
            "360-degree wireless power transmission without moving parts."
        ),
        what_it_does_not_establish=(
            "Kilometre-scale beam control, space qualification, operational areal "
            "mass, or gigawatt-scale mass closure."
        ),
    ),
    TechnologyEntry(
        key="kilometre_scale_retrodirective_beam_control",
        subsystem="RF",
        technology=_FUTURE,
        verification=_UNCHECKED,
        what_exists=(
            "The kilometre-scale retrodirective case is modelled only. Subscale "
            "laboratory demonstrations (CASSIE 112-element array and HARRIER 360-deg "
            "demonstrator) are tracked separately as SUBSCALE_EXPERIMENTALLY_DEMONSTRATED."
        ),
        classification_basis=(
            "No locator establishes kilometre-scale orbital retrodirective phase "
            "control in the examined records. Subscale indoor validation does not "
            "substitute for kilometre-scale metrology or billion-element coherence."
        ),
        what_it_does_not_establish=(
            "Phase-centre position knowledge to millimetres across 1.7 km, which the "
            "phase budget requires."
        ),
    ),
    TechnologyEntry(
        key="rectenna_installed_areal_mass",
        subsystem="RF ground",
        technology=_FUTURE,
        verification=_UNCHECKED,
        what_exists=(
            "No installation at the scale of the declared rectenna ellipse is "
            "recorded in the sources examined here. Rectenna elements "
            "themselves are described in the literature; no element report was "
            "retrieved by this audit."
        ),
        classification_basis=(
            "No source examined here supplies an installed areal mass, which is "
            "why ground mass is reported only as sigma x A over a declared "
            "range. The ellipse axes come from the ledger entry "
            "rectenna_geometry_m; the areal mass comes from no source examined "
            "here. REWORDED 15 September 2026: this entry previously asserted "
            "that such an installation 'does not exist' and that no locator "
            "'exists anywhere'. Both are claims about the world that a bounded "
            "source survey cannot support, and neither is what this audit "
            "established."
        ),
        what_it_does_not_establish=(
            "Any installed areal mass. Ground mass is reported only as sigma x A over a "
            "declared range."
        ),
    ),
)


def entries_for(subsystem: str) -> tuple[TechnologyEntry, ...]:
    """Every entry for one subsystem, in register order."""
    return tuple(e for e in TECHNOLOGY_REGISTER if subsystem.lower() in e.subsystem.lower())


def assert_no_future_modelled_in(entries: Iterable[TechnologyEntry], *, claim: str) -> None:
    """Refuse a present-closure claim that no entry's class can carry.

    Since the 14 September 2026 reclassification the register holds no entry in
    an evidenced class, so this guard rejects every present-closure claim built
    on it.  That is the accurate outcome, not a data defect: a modelled concept
    is a projection, and an entry whose maturity this audit never checked
    supports nothing either.

    Args:
        entries: The technology entries the claim relies on.
        claim: What is being claimed, named in the error.

    Raises:
        ValueError: If any entry is in a class that cannot evidence present
            hardware --- ``FUTURE_MODELLED``, ``NAMED_IN_SOURCE`` or
            ``UNVERIFIED_BACKGROUND``.
    """
    offenders = {e.key: e.technology.value for e in entries if not e.may_support_present_closure}
    if offenders:
        raise ValueError(
            f"{claim} relies on entries that cannot support a claim that closure holds now: "
            f"{offenders}. A modelled concept is a projection however well cited; a component "
            f"named in a source is a fact about the source; unverified background is not "
            f"evidence. State the claim as conditional, or withdraw it."
        )
